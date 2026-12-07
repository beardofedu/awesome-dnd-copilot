#!/usr/bin/env python3
"""Build the static resource catalog from the library's current Markdown."""

import argparse
import html
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
PHASES = {
    "campaign-creation": "Campaign creation",
    "campaign-maintenance": "Campaign maintenance",
    "running-campaign": "Running a campaign",
}
ALL_PHASES = list(PHASES.values())

# Audience is an editorial classification, not a permission or safety guarantee.
AUDIENCES = {
    "campaign-creation/agents/session-zero.md": ["Shared table"],
    "campaign-creation/session-kits/session-zero/README.md": ["Shared table"],
    "campaign-maintenance/session-kits/party-journal/README.md": ["Players"],
    "campaign-maintenance/session-kits/player-submissions/README.md": [
        "DM", "Players"
    ],
    "campaign-maintenance/session-kits/player-safe-release/README.md": [
        "DM", "Players"
    ],
    "campaign-creation/agents/character-builder.md": ["Players"],
    "campaign-maintenance/agents/level-up-advisor.md": ["Players"],
    "campaign-maintenance/skills/player-safe-export-check/SKILL.md": ["DM", "Players"],
    "running-campaign/skills/srd-lookup/SKILL.md": ["DM", "Players"],
}
EXTRAS = [
    ("campaign-creation/templates/campaign-starter/README.md",
     ["Campaign creation"], ["DM"], ["Workspace template"], ["No Copilot required"]),
    ("campaign-creation/templates/player-starter/README.md",
     ["Campaign creation"], ["Players"], ["Workspace template"],
     ["Repository instructions"]),
    ("campaign-creation/templates/campaign-player-site/README.md",
     ["Campaign creation"], ["Players"], ["Static site scaffold", "Manual prompt"],
     ["Chat prompts", "No Copilot required"]),
    ("tools/campaign-starter/README.md", ALL_PHASES, ["DM", "Players"],
     ["Local Python"], ["No Copilot required"]),
    ("campaign-maintenance/actions/session-note-importers/README.md",
     ["Campaign maintenance"], ["DM"], ["Optional Actions workflow"],
     ["No Copilot required"]),
    ("examples/first-campaign/README.md", ALL_PHASES, ["DM", "Players"],
     ["Read-through guide"], ["Repository instructions", "Custom agents", "Chat prompts"]),
]


REPO_URL = "https://github.com/beardofedu/awesome-dnd-copilot"
DEMO_REPORT = "campaign-maintenance/session-kits/campaign-playtester/example-report.md"
DEMO_IMAGES = "examples/first-campaign/campaign/playtest-issues"
DEMO_ISSUES_REPO = "https://github.com/beardofedu/awesome-dnd-campaign-playtest-example"
DEMO_ISSUES_URL = f"{DEMO_ISSUES_REPO}/issues/1"


def plain(text):
    """Reduce the inline Markdown used in source introductions to plain text."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"[*`]", "", text).strip()


def source_text(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    if "/prompts/" in path:
        name = Path(path).name.removesuffix(".prompt.md")
        title = re.match(r"(.+)", name.replace("-", " ").capitalize() + " prompt")
    else:
        title = re.search(r"^# (.+)$", text, re.MULTILINE)
    if not title:
        raise ValueError(f"{path}: missing resource title")
    if "/agents/" in path or "/prompts/" in path or path.endswith("/SKILL.md"):
        description = re.search(r"^description: (.+)$", text, re.MULTILINE)
        if not description:
            raise ValueError(f"{path}: missing front-matter description")
        summary = description.group(1)
    else:
        summary = text[title.end():].strip().split("\n\n", 1)[0]
    return plain(title.group(1)), plain(" ".join(summary.split()))


def resource(path, phases, audiences, setups, features):
    title, summary = source_text(path)
    return dict(path=path, title=title, summary=summary, phase=phases,
                audience=audiences, setup=setups, feature=features)


def resources():
    entries = []
    for folder, phase in PHASES.items():
        entries.append(resource(f"{folder}/copilot-instructions.md", [phase],
                                ["DM"], ["Copy-in instructions"],
                                ["Repository instructions"]))
        for path in sorted((ROOT / folder / "agents").glob("*.md")):
            if path.name == "README.md":
                continue
            relative = path.relative_to(ROOT).as_posix()
            entries.append(resource(relative, [phase],
                                    AUDIENCES.get(relative, ["DM"]),
                                    ["Copy-in agent"], ["Custom agents"]))
        for readme in sorted((ROOT / folder / "session-kits").glob("*/README.md")):
            kit = readme.parent
            relative = readme.relative_to(ROOT).as_posix()
            setups, features = ["Manual prompt"], ["Chat prompts"]
            if (kit / "canvas.prompt.md").is_file():
                setups.append("Canvas generation")
                features.append("Canvas")
            if list(kit.glob("*.recipe.json")):
                setups.append("Optional cloud automation")
                features.append("Cloud automations")
            if list(kit.glob("*.py")):
                setups.append("Local Python")
                features.append("No Copilot required")
            if list(kit.glob("*workflow*.yml*")):
                setups.append("Optional Actions workflow")
            if list(kit.glob("*.workflow.md")):
                setups.append("Optional agentic workflow")
            if (kit / "submission-form.yml").is_file():
                setups.append("Issue form")
            entries.append(resource(relative, [phase],
                                    AUDIENCES.get(relative, ["DM"]),
                                    setups, features))
        for path in sorted((ROOT / folder / "prompts").glob("*.prompt.md")):
            relative = path.relative_to(ROOT).as_posix()
            entries.append(resource(relative, [phase],
                                    AUDIENCES.get(relative, ["DM"]),
                                    ["Copy-in prompt file"], ["Prompt files"]))
        for path in sorted((ROOT / folder / "skills").glob("*/SKILL.md")):
            relative = path.relative_to(ROOT).as_posix()
            setups, features = ["Copy-in skill"], ["Agent Skills"]
            if list(path.parent.glob("*.py")):
                setups.append("Local Python")
            entries.append(resource(relative, [phase],
                                    AUDIENCES.get(relative, ["DM"]),
                                    setups, features))
    entries.extend(resource(*entry) for entry in EXTRAS)
    return sorted(entries, key=lambda entry: (entry["phase"][0], entry["title"]))


def demo_issues():
    """Pair each demo issue image with its title from the demo report."""
    report = (ROOT / DEMO_REPORT).read_text(encoding="utf-8")
    parent = re.search(r"^\*\*Title:\*\* `\[playtest\] (.+)`$", report, re.MULTILINE)
    if not parent:
        raise ValueError(f"{DEMO_REPORT}: missing parent issue title")
    issues = [(f"{DEMO_IMAGES}/parent-report.png", f"Parent report: {parent.group(1)}")]
    for number, title in re.findall(r"^### #\d+ — `\[playtest\] PT-(\d+): (.+)`$",
                                    report, re.MULTILINE):
        issues.append((f"{DEMO_IMAGES}/pt-{number}.png", f"PT-{number}: {title}"))
    for path, _ in issues:
        if not (ROOT / path).is_file():
            raise ValueError(f"missing demo issue image: {path}")
    return issues


def png_size(path):
    header = (ROOT / path).read_bytes()[16:24]
    return int.from_bytes(header[:4], "big"), int.from_bytes(header[4:], "big")


def render_demo():
    (parent_path, parent_title), *findings = demo_issues()
    width, height = png_size(parent_path)
    blob = f"{REPO_URL}/blob/main/"
    # The demo issues were filed in report order: the parent is #1, PT-01 is #2, and so on.
    items = "".join(
        f'<li><a href="{DEMO_ISSUES_REPO}/issues/{number}">{html.escape(title)}</a> '
        f'<span class="demo-meta">(#{number}, <a href="{blob}{html.escape(path, quote=True)}" '
        f'aria-label="Image of PT-{number - 1:02d}">image</a>)</span></li>'
        for number, (path, title) in enumerate(findings, start=2)
    )
    return (
        '<section class="panel demo" aria-labelledby="demo-heading">\n'
        '  <h2 id="demo-heading">Demo: playtest issues for the first campaign</h2>\n'
        '  <p>The <a href="' + blob + 'campaign-maintenance/session-kits/campaign-playtester/README.md">'
        'Campaign Playtester</a> ran on the fictional <a href="' + blob
        + 'examples/first-campaign/README.md">first-campaign walkthrough</a>. It drafted one '
        f'parent report and {len(findings)} sub-issues, each with evidence and potential '
        'solutions. The images below show the drafts. The same issues are filed in the '
        f'<a href="{DEMO_ISSUES_URL}">example repository</a>. Read the full '
        f'<a href="{blob}{DEMO_REPORT}">demo report</a>.</p>\n'
        '  <div class="demo-grid">\n'
        f'    <figure><a href="{blob}{parent_path}"><img src="{blob}{parent_path}?raw=true" '
        f'alt="Draft parent issue: {html.escape(parent_title, quote=True)}, with a findings '
        f'table and a sub-issues list" width="{width}" height="{height}" loading="lazy"></a>\n'
        f'    <figcaption><a href="{DEMO_ISSUES_URL}">{html.escape(parent_title)}</a> '
        '(#1)</figcaption></figure>\n'
        f'    <div><h3>Filed sub-issues</h3><ol class="demo-list">{items}</ol></div>\n'
        '  </div>\n'
        '</section>'
    )


def render():
    entries = resources()
    controls = []
    for key, label in [("phase", "Campaign phase"), ("audience", "Audience"),
                       ("setup", "Setup type"), ("feature", "Copilot feature")]:
        values = sorted({value for entry in entries for value in entry[key]})
        options = "".join(f'<option>{html.escape(value)}</option>' for value in values)
        controls.append(
            f'<div><label for="{key}">{label}</label>'
            f'<select id="{key}" class="form-select" name="{key}">'
            f'<option value="">All</option>{options}</select></div>'
        )
    cards = []
    for entry in entries:
        attributes = " ".join(
            f'data-{key}="{html.escape("|".join(entry[key]), quote=True)}"'
            for key in ("phase", "audience", "setup", "feature")
        )
        details = "".join(
            f"<div><dt>{label}</dt><dd><ul class=\"tags\">"
            + "".join(f'<li class="tag">{html.escape(value)}</li>' for value in entry[key])
            + "</ul></dd></div>"
            for key, label in [("phase", "Phase"), ("audience", "Audience"),
                               ("setup", "Setup"), ("feature", "Copilot")]
        )
        path = html.escape(entry["path"], quote=True)
        cards.append(
            f'<li class="resource" {attributes}>\n'
            f'  <article class="panel"><h3><a href="https://github.com/beardofedu/awesome-dnd-copilot/'
            f'blob/main/{path}">{html.escape(entry["title"])}</a></h3>\n'
            f'  <p class="summary">{html.escape(entry["summary"])}</p>\n'
            f'  <dl>{details}</dl>\n'
            f'  <p class="source"><span class="sr-only">Source file: </span>{path}</p>'
            f'</article>\n</li>'
        )
    template = (HERE / "page.html").read_text(encoding="utf-8")
    return (template.replace("{{filters}}", "\n".join(controls))
            .replace("{{demo}}", render_demo())
            .replace("{{cards}}", "\n".join(cards))
            .replace("{{count}}", str(len(entries))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="fail if the committed catalog needs regeneration")
    args = parser.parse_args()
    output = render()
    destination = HERE / "index.html"
    if args.check:
        if not destination.is_file() or destination.read_text(encoding="utf-8") != output:
            parser.exit(1, "Catalog is stale. Run python3 catalog/build.py\n")
        print("Catalog matches current source resources.")
    else:
        destination.write_text(output, encoding="utf-8")
        print(f"Built {len(resources())} resources in catalog/index.html")


if __name__ == "__main__":
    main()
