#!/usr/bin/env python3
"""Check Copilot customization files in this repository for common mistakes.

Checks custom agents (`<phase>/agents/*.md`, except README.md), prompt files
(`<phase>/prompts/*.prompt.md`), and Agent Skills (`<phase>/skills/*/SKILL.md`).
Uses only the Python standard library, so front matter is parsed with a small
YAML subset reader that covers the shapes these files use.

Usage: python3 tools/agent-lint/check_agents.py [--root PATH]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PHASES = ("campaign-creation", "campaign-maintenance", "running-campaign")
TOOL_ALIASES = {"execute", "read", "edit", "search", "agent", "web", "todo"}
MCP_TOOL = re.compile(r"^[A-Za-z0-9_.-]+/(\*|[A-Za-z0-9_.-]+)$")
SKILL_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_BODY = 30_000
AGENT_KEYS = {
    "name", "description", "tools", "target", "model", "handoffs",
    "disable-model-invocation", "user-invocable", "mcp-servers", "metadata",
    "argument-hint",
}
PROMPT_KEYS = {"description", "agent", "tools", "argument-hint", "model", "name"}
HANDOFF_KEYS = {"label", "agent", "prompt", "send", "model"}


def _scalar(value: str):
    value = value.strip()
    if value.startswith(("'", '"')) and value.endswith(value[0]) and len(value) > 1:
        return value[1:-1]
    if value in ("true", "false"):
        return value == "true"
    return value


def _split_comment(value: str) -> tuple[str, str]:
    if value.lstrip().startswith(("'", '"')):
        return value, ""
    match = re.search(r"\s#\s?(.*)$", value)
    if match:
        return value[: match.start()], match.group(1).strip()
    return value, ""


def split_front_matter(text: str) -> tuple[list[str], str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 3)
    if end == -1:
        return None
    return text[4:end].splitlines(), text[end + 5:]


def parse_front_matter(lines: list[str]) -> tuple[dict, dict, list[str]]:
    """Return (data, comments, errors) for a small YAML subset."""
    data: dict = {}
    comments: dict = {}
    errors: list[str] = []
    key = None
    item: dict | None = None
    for number, raw in enumerate(lines, 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if indent == 0:
            match = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
            if not match:
                errors.append(f"front matter line {number} is not 'key: value'")
                key = None
                continue
            key, rest = match.group(1), match.group(2)
            if key in data:
                errors.append(f"duplicate front-matter key '{key}'")
            rest, comment = _split_comment(rest)
            comments[key] = comment
            rest = rest.strip()
            item = None
            if not rest:
                data[key] = None
            elif rest.startswith("[") and rest.endswith("]"):
                inner = rest[1:-1].strip()
                data[key] = [_scalar(v) for v in inner.split(",")] if inner else []
            else:
                data[key] = _scalar(rest)
            continue
        if key is None:
            errors.append(f"front matter line {number} is indented without a key")
            continue
        if line.startswith("- "):
            if data[key] is None:
                data[key] = []
            if not isinstance(data[key], list):
                errors.append(f"'{key}' mixes a value and list items")
                continue
            entry, _ = _split_comment(line[2:])
            pair = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", entry)
            if pair and not MCP_TOOL.match(entry.strip()):
                item = {pair.group(1): _scalar(pair.group(2))}
                data[key].append(item)
            else:
                item = None
                data[key].append(_scalar(entry))
            continue
        pair = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if pair and item is not None:
            item[pair.group(1)] = _scalar(_split_comment(pair.group(2))[0])
        elif pair and (data[key] is None or isinstance(data[key], dict)):
            if data[key] is None:
                data[key] = {}
            data[key][pair.group(1)] = _scalar(pair.group(2))
        else:
            errors.append(f"front matter line {number} could not be parsed")
    return data, comments, errors


def _check_tools(data: dict, comments: dict, errors: list[str]) -> None:
    if "tools" not in data:
        return
    tools = data["tools"]
    if not isinstance(tools, list):
        errors.append("'tools' must be a list")
        return
    if not tools and not comments.get("tools"):
        errors.append(
            "'tools: []' disables every tool; add a trailing comment explaining "
            "why, for example: tools: []  # Works only from supplied text"
        )
    for tool in tools:
        if not isinstance(tool, str) or not tool:
            errors.append(f"tool entry {tool!r} must be a string")
        elif tool not in TOOL_ALIASES and tool != "*" and not MCP_TOOL.match(tool):
            errors.append(
                f"unknown tool '{tool}' would be silently ignored; use one of "
                f"{', '.join(sorted(TOOL_ALIASES))}, 'server/tool', or 'server/*'"
            )


def _parse(path: Path, errors: list[str]):
    text = path.read_text(encoding="utf-8")
    parts = split_front_matter(text)
    if parts is None:
        errors.append("missing YAML front matter between '---' lines")
        return None, None, None
    lines, body = parts
    data, comments, parse_errors = parse_front_matter(lines)
    errors.extend(parse_errors)
    return data, comments, body


def _require_text(data: dict, key: str, errors: list[str]) -> None:
    if not isinstance(data.get(key), str) or not data[key].strip():
        errors.append(f"'{key}' is required and must be non-empty text")


def check_agent(path: Path) -> tuple[list[str], dict | None]:
    errors: list[str] = []
    data, comments, body = _parse(path, errors)
    if data is None:
        return errors, None
    _require_text(data, "name", errors)
    _require_text(data, "description", errors)
    if "tools" not in data:
        errors.append("'tools' is required (repository convention)")
    _check_tools(data, comments, errors)
    for key in sorted(set(data) - AGENT_KEYS):
        errors.append(f"unknown front-matter key '{key}'")
    for key in ("disable-model-invocation", "user-invocable"):
        if key in data and not isinstance(data[key], bool):
            errors.append(f"'{key}' must be true or false")
    handoffs = data.get("handoffs")
    if handoffs is not None:
        if not isinstance(handoffs, list) or not all(isinstance(h, dict) for h in handoffs):
            errors.append("'handoffs' must be a list of mappings")
        else:
            for index, handoff in enumerate(handoffs, 1):
                for key in ("label", "agent"):
                    if not isinstance(handoff.get(key), str) or not handoff[key]:
                        errors.append(f"handoff {index} needs a '{key}'")
                for key in sorted(set(handoff) - HANDOFF_KEYS):
                    errors.append(f"handoff {index} has unknown key '{key}'")
                if "send" in handoff and not isinstance(handoff["send"], bool):
                    errors.append(f"handoff {index} 'send' must be true or false")
    if len(body) > MAX_BODY:
        errors.append(f"body is {len(body)} characters; the limit is {MAX_BODY}")
    if not re.search(r"^# \S", body, re.M):
        errors.append("body needs a '# Title' heading")
    return errors, data


def check_prompt(path: Path) -> tuple[list[str], dict | None]:
    errors: list[str] = []
    data, comments, body = _parse(path, errors)
    if data is None:
        return errors, None
    _require_text(data, "description", errors)
    _check_tools(data, comments, errors)
    for key in sorted(set(data) - PROMPT_KEYS):
        errors.append(f"unknown front-matter key '{key}'")
    if not body.strip():
        errors.append("prompt body is empty")
    for variable in re.findall(r"\$\{([^}]*)\}", body):
        if not re.match(r"^(input:[A-Za-z0-9_]+(:[^}]*)?|selection|selectedText|file|"
                        r"fileBasename|fileDirname|fileBasenameNoExtension|"
                        r"workspaceFolder|workspaceFolderBasename)$", variable):
            errors.append(f"unrecognized prompt variable '${{{variable}}}'")
    return errors, data


def check_skill(path: Path) -> list[str]:
    errors: list[str] = []
    data, _, body = _parse(path, errors)
    if data is None:
        return errors
    _require_text(data, "name", errors)
    _require_text(data, "description", errors)
    name = data.get("name")
    if isinstance(name, str):
        if name != path.parent.name:
            errors.append(f"'name' ({name}) must match the directory name ({path.parent.name})")
        if not SKILL_NAME.match(name) or len(name) > 64:
            errors.append("'name' must be lowercase words joined by hyphens, at most 64 characters")
    description = data.get("description")
    if isinstance(description, str) and len(description) > 1024:
        errors.append("'description' must be at most 1024 characters")
    if not body.strip():
        errors.append("skill body is empty")
    return errors


def run(root: Path) -> list[str]:
    problems: list[str] = []
    names: dict[str, Path] = {}
    handoffs: list[tuple[Path, str]] = []
    for phase in PHASES:
        for path in sorted((root / phase / "agents").glob("*.md")):
            if path.name == "README.md":
                continue
            errors, data = check_agent(path)
            problems += [f"{path.relative_to(root)}: {e}" for e in errors]
            if not data:
                continue
            name = data.get("name")
            if isinstance(name, str) and name:
                if name in names:
                    problems.append(
                        f"{path.relative_to(root)}: name '{name}' is also used by "
                        f"{names[name].relative_to(root)}"
                    )
                names[name] = path
            for handoff in data.get("handoffs") or []:
                if isinstance(handoff, dict) and isinstance(handoff.get("agent"), str):
                    handoffs.append((path, handoff["agent"]))
        for path in sorted((root / phase / "prompts").glob("*.prompt.md")):
            errors, data = check_prompt(path)
            problems += [f"{path.relative_to(root)}: {e}" for e in errors]
            if data and isinstance(data.get("agent"), str):
                handoffs.append((path, data["agent"]))
        for path in sorted((root / phase / "skills").glob("*/SKILL.md")):
            problems += [f"{path.relative_to(root)}: {e}" for e in check_skill(path)]
    for path, target in handoffs:
        if target not in names and target not in ("agent", "ask", "edit", "plan"):
            problems.append(
                f"{path.relative_to(root)}: agent '{target}' does not match "
                "any agent 'name' in this repository"
            )
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(argv)
    problems = run(args.root)
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f"{len(problems)} problem(s) found.", file=sys.stderr)
        return 1
    print("All agents, prompt files, and skills passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
