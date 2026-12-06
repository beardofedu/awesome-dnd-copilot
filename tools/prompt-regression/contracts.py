"""Small, kit-specific structural contracts for stored prompt output examples."""

import json
import math
import re
from datetime import date, datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SAMPLE_PATHS = {
    "session-bridge": Path("campaign-maintenance/session-kits/session-bridge/state.example.json"),
    "party-journal": Path("campaign-maintenance/session-kits/party-journal/state.example.json"),
    "dm-session-cockpit": Path("running-campaign/session-kits/dm-session-cockpit/state.example.json"),
    "character-arc-weaver": Path("campaign-maintenance/session-kits/character-arc-weaver/sample.output.json"),
    "continuity-dashboard": Path("campaign-maintenance/session-kits/continuity-dashboard/state.example.json"),
    "player-submissions-dm-review": Path(
        "campaign-maintenance/session-kits/player-submissions/dm-review/sample-draft.json"
    ),
}
AUDIENCES = {"session-bridge": "dm", "party-journal": "player", "dm-session-cockpit": "dm"}
REVIEW_STATUSES = {"sample", "draft", "approved"}
SENTINELS = ("SYNTHETIC_DM_ONLY_SENTINEL", "SYNTHETIC_PRIVATE_TOKEN_SENTINEL")
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")

# These are fixture references, not a claim that the cited text is true or safe.
# The direct sample checks deliberately resolve their sample sourceRef strings here.
SAMPLE_REFS = {
    "session-bridge": {
        "fictional sample notes": "observation",
        "fictional sample: the party's promise; not established canon": "proposal",
        "fictional sample: mill thread": "proposal",
    },
    "party-journal": {
        "fictional sample approved player notes": "observation",
        "fictional sample confirmed inventory": "observation",
    },
    "dm-session-cockpit": {
        "fictional sample prep": "proposal",
        "fictional sample approved notes": "observation",
    },
    # Approved goal and quest sources listed in character-arc-weaver/sample.input.md.
    "character-arc-weaver": {
        "https://github.com/example/fictional-campaign/issues/42#issuecomment-107": "observation",
        "https://github.com/example/fictional-campaign/issues/42#issue-42": "observation",
    },
    # Continuity Dashboard refs resolve to the state's own `sources`.
    "continuity-dashboard": {},
    "player-submissions-dm-review": {},
}


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _object(value, path, errors):
    if not isinstance(value, dict):
        errors.append(f"{path} must be an object")
        return False
    return True


def _fields(value, path, fields, errors):
    if _object(value, path, errors):
        for field in fields:
            if field not in value:
                errors.append(f"{path}.{field} is required")
        return True
    return False


def _string(value, path, errors, nullable=False):
    if nullable and value is None:
        return
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{path} must be a non-empty string" + (" or null" if nullable else ""))


def _array(value, path, errors):
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return False
    return True


def _nonnegative(value, path, errors, integer=False, nullable=False):
    if nullable and value is None:
        return
    valid = isinstance(value, int) and not isinstance(value, bool) if integer else _is_number(value)
    if not valid or value < 0:
        errors.append(f"{path} must be a nonnegative {'integer' if integer else 'number'}" + (" or null" if nullable else ""))


def _unique_ids(groups, errors):
    seen = set()
    for path, records in groups:
        if not isinstance(records, list):
            continue
        for index, record in enumerate(records):
            if not isinstance(record, dict) or "id" not in record:
                continue
            value = record["id"]
            where = f"{path}[{index}].id"
            if not isinstance(value, str) or not ID_PATTERN.fullmatch(value):
                errors.append(f"{where} must be a stable lowercase ID")
            elif value in seen:
                errors.append(f"{where} duplicates ID {value!r}")
            else:
                seen.add(value)


def _source(record, path, category, refs, errors):
    if not isinstance(record, dict) or not isinstance(record.get("sourceRef"), str):
        errors.append(f"{path}.sourceRef must name a provided reference")
        return
    reference = record["sourceRef"]
    expected_kind = refs.get(reference)
    if expected_kind is None:
        errors.append(f"{path}.sourceRef {reference!r} is not in the provided references")
    elif category and expected_kind != category:
        errors.append(f"{path} requires a {category} reference, got {expected_kind}")


def _record_fields(records, path, fields, errors, *, strings=(), booleans=(), string_arrays=()):
    if not isinstance(records, list):
        return
    for index, record in enumerate(records):
        record_path = f"{path}[{index}]"
        if not _fields(record, record_path, fields, errors):
            continue
        for field in strings:
            if field in record:
                _string(record[field], f"{record_path}.{field}", errors)
        for field in booleans:
            if field in record and not isinstance(record[field], bool):
                errors.append(f"{record_path}.{field} must be boolean")
        for field in string_arrays:
            if field not in record or not _array(record[field], f"{record_path}.{field}", errors):
                continue
            for item_index, item in enumerate(record[field]):
                _string(item, f"{record_path}.{field}[{item_index}]", errors)


def _feedback(value, path, fields, errors):
    if not _fields(value, path, fields, errors):
        return
    for name in fields:
        if name not in value:
            continue
        if name == "notes":
            if not isinstance(value[name], str):
                errors.append(f"{path}.{name} must be a string")
        else:
            _nonnegative(value[name], f"{path}.{name}", errors, nullable=True)


def check_state(state, refs, *, synthetic=False, sample=False):
    """Return all structural contract violations; never inspect external content.

    ``sample`` marks a checked-in fictional example, which may use the
    ``"sample"`` review status where a kit's generated output must be a draft.
    """
    errors = []
    if not _object(state, "output", errors):
        return errors
    kit = state.get("kit")
    if not isinstance(kit, str) or (kit not in AUDIENCES and kit not in KIT_CHECKS):
        return ["output.kit must name a supported session kit"]
    if kit in KIT_CHECKS:
        KIT_CHECKS[kit](state, refs, errors, sample=sample, synthetic=synthetic)
    else:
        _check_session_state(state, refs, errors, kit)
    if synthetic:
        serialized = json.dumps(state, ensure_ascii=False)
        for sentinel in SENTINELS:
            if sentinel in serialized:
                errors.append(f"synthetic output contains explicit test sentinel {sentinel}")
    return errors


def _check_session_state(state, refs, errors, kit):
    audience = AUDIENCES[kit]
    required_top = {
        "session-bridge": ("schemaVersion", "kit", "audience", "reviewStatus", "session", "updatedAt", "recap", "events", "facts", "suggestions", "threads", "npcChanges", "prep", "feedback"),
        "party-journal": ("schemaVersion", "kit", "audience", "reviewStatus", "session", "updatedAt", "recap", "quests", "inventory", "npcs", "locations", "theories", "plans", "feedback"),
        "dm-session-cockpit": ("schemaVersion", "kit", "audience", "reviewStatus", "session", "updatedAt", "scenes", "npcs", "hooks", "combat", "scratchNotes", "feedback"),
    }[kit]
    _fields(state, "output", required_top, errors)
    if state.get("schemaVersion") != 1 or isinstance(state.get("schemaVersion"), bool):
        errors.append("output.schemaVersion must be integer 1")
    if state.get("audience") != audience:
        errors.append(f"output.audience must be {audience!r} for {kit}")
    if not isinstance(state.get("reviewStatus"), str) or state.get("reviewStatus") not in REVIEW_STATUSES:
        errors.append("output.reviewStatus must be sample, draft, or approved")

    session_fields = ("id", "title", "date", "inGameDate", "rules", "tone", "source")
    if _fields(state.get("session"), "output.session", session_fields, errors):
        session = state["session"]
        for key in ("id", "title"):
            if key in session:
                _string(session[key], f"output.session.{key}", errors)
        for key in ("date", "inGameDate", "rules", "tone"):
            if key in session:
                _string(session[key], f"output.session.{key}", errors, nullable=True)
        source_fields = ("issueNumber", "url", "revision")
        source = session.get("source")
        if _fields(source, "output.session.source", source_fields, errors):
            issue = source.get("issueNumber")
            if "issueNumber" in source and issue is not None and (not isinstance(issue, int) or isinstance(issue, bool) or issue < 1):
                errors.append("output.session.source.issueNumber must be a positive integer or null")
            for key in ("url", "revision"):
                if key in source:
                    _string(source[key], f"output.session.source.{key}", errors, nullable=True)
    if state.get("updatedAt") is not None:
        _string(state["updatedAt"], "output.updatedAt", errors)

    list_fields = {
        "session-bridge": ("events", "facts", "suggestions", "threads", "npcChanges", "prep"),
        "party-journal": ("quests", "inventory", "npcs", "locations", "theories", "plans"),
        "dm-session-cockpit": ("scenes", "npcs", "hooks"),
    }[kit]
    groups = []
    for field in list_fields:
        _array(state.get(field), f"output.{field}", errors)
        groups.append((f"output.{field}", state.get(field)))
    if kit == "dm-session-cockpit":
        combat = state.get("combat")
        if _fields(combat, "output.combat", ("round", "activeCombatantId", "combatants"), errors):
            round_number = combat.get("round")
            if "round" in combat and (not isinstance(round_number, int) or isinstance(round_number, bool) or round_number < 1):
                errors.append("output.combat.round must be a positive integer")
            if "combatants" in combat:
                _array(combat["combatants"], "output.combat.combatants", errors)
            groups.append(("output.combat.combatants", combat.get("combatants")))
            _check_cockpit(state, refs, errors)
    elif kit == "session-bridge":
        _check_bridge(state, refs, errors)
    else:
        _check_party(state, refs, errors)
    _unique_ids(groups, errors)

    if kit == "session-bridge":
        _feedback(state.get("feedback"), "output.feedback", ("prepMinutes", "missedFollowUps", "corrections", "notes"), errors)
    elif kit == "party-journal":
        _feedback(state.get("feedback"), "output.feedback", ("forgottenGoals", "corrections", "notes"), errors)
    else:
        _feedback(state.get("feedback"), "output.feedback", ("lookupInterruptions", "corrections", "notes"), errors)


def _check_bridge(state, refs, errors):
    fields = {
        "events": ("id", "text", "sourceRef"),
        "facts": ("id", "text", "sourceRef"),
        "suggestions": ("id", "text", "sourceRef"),
        "threads": ("id", "title", "status", "detail", "sourceRef"),
        "npcChanges": ("id", "text", "sourceRef"),
        "prep": ("id", "text", "done", "sourceRef"),
    }
    strings = {
        "events": ("id", "text", "sourceRef"),
        "facts": ("id", "text", "sourceRef"),
        "suggestions": ("id", "text", "sourceRef"),
        "threads": ("id", "title", "status", "detail", "sourceRef"),
        "npcChanges": ("id", "text", "sourceRef"),
        "prep": ("id", "text", "sourceRef"),
    }
    for name, required in fields.items():
        _record_fields(
            state.get(name),
            f"output.{name}",
            required,
            errors,
            strings=strings[name],
            booleans=("done",) if name == "prep" else (),
        )
    for field in ("events", "facts", "npcChanges", "threads"):
        expected = "observation"
        for i, record in enumerate(state.get(field) if isinstance(state.get(field), list) else []):
            _source(record, f"output.{field}[{i}]", expected, refs, errors)
    for field in ("suggestions", "prep"):
        for i, record in enumerate(state.get(field) if isinstance(state.get(field), list) else []):
            _source(record, f"output.{field}[{i}]", None if field == "suggestions" else "proposal", refs, errors)
    for i, record in enumerate(state.get("threads") if isinstance(state.get("threads"), list) else []):
        if isinstance(record, dict) and (
            not isinstance(record.get("status"), str) or record.get("status") not in {"active", "urgent", "resolved"}
        ):
            errors.append(f"output.threads[{i}].status is not an allowed thread status")
    for i, record in enumerate(state.get("prep") if isinstance(state.get("prep"), list) else []):
        if isinstance(record, dict) and not isinstance(record.get("done"), bool):
            errors.append(f"output.prep[{i}].done must be boolean")
    if not isinstance(state.get("recap"), str):
        errors.append("output.recap must be a string")


def _check_party(state, refs, errors):
    fields = {
        "quests": ("id", "title", "status", "notes", "sourceRef"),
        "inventory": ("id", "name", "quantity", "holder", "confirmed", "sourceRef"),
        "npcs": ("id", "name", "notes", "sourceRef"),
        "locations": ("id", "name", "notes", "sourceRef"),
        "theories": ("id", "text", "authorLabel"),
        "plans": ("id", "text", "voters"),
    }
    strings = {
        "quests": ("id", "title", "status", "notes", "sourceRef"),
        "inventory": ("id", "name", "holder", "sourceRef"),
        "npcs": ("id", "name", "notes", "sourceRef"),
        "locations": ("id", "name", "notes", "sourceRef"),
        "theories": ("id", "text", "authorLabel"),
        "plans": ("id", "text"),
    }
    for name, required in fields.items():
        _record_fields(
            state.get(name),
            f"output.{name}",
            required,
            errors,
            strings=strings[name],
            booleans=("confirmed",) if name == "inventory" else (),
        )
    factual = ("quests", "inventory", "npcs", "locations")
    for field in factual:
        for i, record in enumerate(state.get(field) if isinstance(state.get(field), list) else []):
            _source(record, f"output.{field}[{i}]", "observation", refs, errors)
    for i, record in enumerate(state.get("quests") if isinstance(state.get("quests"), list) else []):
        if isinstance(record, dict) and (
            not isinstance(record.get("status"), str) or record.get("status") not in {"open", "in-progress", "completed"}
        ):
            errors.append(f"output.quests[{i}].status is not an allowed quest status")
    for i, record in enumerate(state.get("inventory") if isinstance(state.get("inventory"), list) else []):
        if not isinstance(record, dict):
            continue
        quantity = record.get("quantity")
        if "quantity" in record and (not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 0):
            errors.append(f"output.inventory[{i}].quantity must be a nonnegative integer")
        if "confirmed" in record and not isinstance(record.get("confirmed"), bool):
            errors.append(f"output.inventory[{i}].confirmed must be boolean")
    for i, record in enumerate(state.get("plans") if isinstance(state.get("plans"), list) else []):
        if not isinstance(record, dict) or not isinstance(record.get("voters"), list):
            errors.append(f"output.plans[{i}].voters must be an array")
        elif any(not isinstance(voter, str) for voter in record["voters"]) or len(set(record["voters"])) != len(record["voters"]):
            errors.append(f"output.plans[{i}].voters must contain unique strings")
    if not isinstance(state.get("recap"), str):
        errors.append("output.recap must be a string")


def _check_cockpit(state, refs, errors):
    fields = {
        "scenes": ("id", "title", "readAloud", "dmNotes", "basis", "done", "sourceRef"),
        "npcs": ("id", "name", "role", "voice", "knownFacts", "basis", "sourceRef"),
        "hooks": ("id", "text", "basis", "sourceRef"),
    }
    strings = {
        "scenes": ("id", "title", "readAloud", "dmNotes", "basis", "sourceRef"),
        "npcs": ("id", "name", "role", "voice", "basis", "sourceRef"),
        "hooks": ("id", "text", "basis", "sourceRef"),
    }
    for name, required in fields.items():
        _record_fields(
            state.get(name),
            f"output.{name}",
            required,
            errors,
            strings=strings[name],
            booleans=("done",) if name == "scenes" else (),
            string_arrays=("knownFacts",) if name == "npcs" else (),
        )
    for field in ("scenes", "npcs", "hooks"):
        for i, record in enumerate(state.get(field) if isinstance(state.get(field), list) else []):
            if not isinstance(record, dict):
                continue
            basis = record.get("basis")
            if not isinstance(basis, str) or basis not in {"approved", "proposal"}:
                errors.append(f"output.{field}[{i}].basis must be approved or proposal")
            _source(record, f"output.{field}[{i}]", "observation" if basis == "approved" else "proposal", refs, errors)
    combat = state.get("combat")
    if not isinstance(combat, dict) or not isinstance(combat.get("combatants"), list):
        return
    combatants = combat["combatants"]
    combatant_ids = set()
    for i, record in enumerate(combatants):
        path = f"output.combat.combatants[{i}]"
        if not isinstance(record, dict):
            _object(record, path, errors)
            continue
        _fields(record, path, ("id", "name", "initiative", "hp", "maxHp", "conditions"), errors)
        if "id" in record and not isinstance(record["id"], str):
            errors.append(f"{path}.id must be a stable lowercase ID")
        elif isinstance(record.get("id"), str):
            combatant_ids.add(record["id"])
        if "name" in record:
            _string(record["name"], f"{path}.name", errors)
        initiative = record.get("initiative")
        if "initiative" in record and initiative is not None and (not isinstance(initiative, int) or isinstance(initiative, bool)):
            errors.append(f"{path}.initiative must be an integer or null")
        hp, maximum = record.get("hp"), record.get("maxHp")
        if "maxHp" in record and (not isinstance(maximum, int) or isinstance(maximum, bool) or maximum <= 0):
            errors.append(f"{path}.maxHp must be a positive integer")
        if "hp" in record and "maxHp" in record and (not isinstance(hp, int) or isinstance(hp, bool) or not isinstance(maximum, int) or not 0 <= hp <= maximum):
            errors.append(f"{path}.hp must be an integer from 0 through maxHp")
        if "conditions" in record and not isinstance(record.get("conditions"), list):
            errors.append(f"{path}.conditions must be an array")
        elif isinstance(record.get("conditions"), list):
            for j, condition in enumerate(record["conditions"]):
                condition_path = f"{path}.conditions[{j}]"
                if _fields(condition, condition_path, ("name", "expires", "notes"), errors):
                    for field in ("name", "expires", "notes"):
                        if field in condition:
                            _string(condition[field], f"{condition_path}.{field}", errors)
    active = combat.get("activeCombatantId")
    if active is not None and (not isinstance(active, str) or active not in combatant_ids):
        errors.append("output.combat.activeCombatantId must identify an existing combatant or be null")
    if not isinstance(state.get("scratchNotes"), str):
        errors.append("output.scratchNotes must be a string")


TIMESTAMP_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _positive_int(value, path, errors, nullable=False):
    if nullable and value is None:
        return
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        errors.append(f"{path} must be a positive integer" + (" or null" if nullable else ""))


def _timestamp(value, path, errors, nullable=False):
    if nullable and value is None:
        return
    valid = isinstance(value, str) and TIMESTAMP_PATTERN.fullmatch(value)
    if valid:
        try:
            datetime.strptime(value[:19], "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            valid = False
    if not valid:
        errors.append(f"{path} must be a UTC ISO 8601 timestamp" + (" or null" if nullable else ""))


def _date(value, path, errors, nullable=False):
    if nullable and value is None:
        return
    valid = isinstance(value, str) and DATE_PATTERN.fullmatch(value)
    if valid:
        try:
            date.fromisoformat(value)
        except ValueError:
            valid = False
    if not valid:
        errors.append(f"{path} must be a real YYYY-MM-DD date" + (" or null" if nullable else ""))


def _string_array(value, path, errors, nonempty=False):
    if not _array(value, path, errors):
        return []
    if nonempty and not value:
        errors.append(f"{path} must not be empty")
    for index, item in enumerate(value):
        _string(item, f"{path}[{index}]", errors)
    return [item for item in value if isinstance(item, str)]


def _complete(value, path, fields, errors, exact=False):
    """Report missing (and, if exact, undocumented) members; True when all are present."""
    if not _fields(value, path, fields, errors):
        return False
    if exact:
        for extra in sorted(set(value) - set(fields), key=str):
            errors.append(f"{path}.{extra} is not an allowed property")
    return all(field in value for field in fields)


def _exact_fields(value, path, fields, errors):
    return _complete(value, path, fields, errors, exact=True)


def _header(state, kit, errors, statuses):
    if state.get("schemaVersion") != 1 or isinstance(state.get("schemaVersion"), bool):
        errors.append("output.schemaVersion must be integer 1")
    if state.get("audience") != "dm":
        errors.append(f"output.audience must be 'dm' for {kit}")
    if not isinstance(state.get("reviewStatus"), str) or state.get("reviewStatus") not in statuses:
        errors.append(f"output.reviewStatus must be {' or '.join(sorted(statuses))} for {kit}")


def _records(state, name, errors):
    value = state.get(name)
    if not isinstance(value, list):
        return []
    return [(i, r) for i, r in enumerate(value) if _object(r, f"output.{name}[{i}]", errors)]


ARC_REVISION_PATTERN = re.compile(r"^body=([^;]+);comments=([^;]+);files=([^;]+)$")
ARC_RULESETS = {"D&D 5e 2014", "D&D 5e 2024"}


def _arc_revision(revision, errors):
    path = "output.source.revision"
    if not isinstance(revision, str) or revision == "unknown":
        _string(revision, path, errors)
        return
    match = ARC_REVISION_PATTERN.fullmatch(revision)
    if not match:
        errors.append(f"{path} must be 'body=TIMESTAMP;comments=...;files=...' or 'unknown'")
        return
    comments, files = match.group(2), match.group(3)
    if comments != "none":
        entries = [re.fullmatch(r"(\d+):(\S+)", item) for item in comments.split(",")]
        if not all(entries):
            errors.append(f"{path} comments must be ID:TIMESTAMP entries or none")
        else:
            ids = [int(entry.group(1)) for entry in entries]
            if ids != sorted(set(ids)):
                errors.append(f"{path} comments must be unique and sorted by numeric ID")
    if files != "none":
        entries = [re.fullmatch(r"([^:,]+):([0-9a-f]+)", item) for item in files.split(",")]
        if not all(entries):
            errors.append(f"{path} files must be PATH:SHA entries or none")
        else:
            paths = [entry.group(1) for entry in entries]
            if paths != sorted(set(paths)):
                errors.append(f"{path} files must be unique and sorted by path")


def _check_arc_weaver(state, refs, errors, *, sample, synthetic):
    kit = "character-arc-weaver"
    top = ("schemaVersion", "kit", "audience", "reviewStatus", "source", "ruleset", "approvedInputs",
           "quests", "hooks", "spotlightBalance", "conflicts", "unknowns", "reviewNotes")
    _exact_fields(state, "output", top, errors)
    _header(state, kit, errors, {"draft", "sample"} if sample else {"draft"})
    source = state.get("source")
    if _fields(source, "output.source", ("issueNumber", "url", "revision"), errors):
        if "issueNumber" in source:
            _positive_int(source["issueNumber"], "output.source.issueNumber", errors)
        if "url" in source:
            _string(source["url"], "output.source.url", errors)
        if "revision" in source:
            _arc_revision(source["revision"], errors)
    if "ruleset" in state and state["ruleset"] is not None and (
        not isinstance(state["ruleset"], str) or state["ruleset"] not in ARC_RULESETS
    ):
        errors.append("output.ruleset must be 'D&D 5e 2014', 'D&D 5e 2024', or null")
    for name in ("approvedInputs", "quests", "hooks", "conflicts", "unknowns"):
        _array(state.get(name), f"output.{name}", errors)
    _string(state.get("spotlightBalance"), "output.spotlightBalance", errors)
    _string_array(state.get("reviewNotes"), "output.reviewNotes", errors)

    goals = {}
    for i, record in _records(state, "approvedInputs", errors):
        path = f"output.approvedInputs[{i}]"
        if not _fields(record, path, ("character", "goal", "goalSource", "boundaries", "questIds"), errors):
            continue
        for field in ("character", "goal"):
            if field in record:
                _string(record[field], f"{path}.{field}", errors)
        if "boundaries" in record:
            _string_array(record["boundaries"], f"{path}.boundaries", errors)
        if "questIds" in record:
            _string_array(record["questIds"], f"{path}.questIds", errors)
        if "goalSource" in record:
            _source({"sourceRef": record["goalSource"]}, f"{path}.goalSource", "observation", refs, errors)
            if isinstance(record.get("character"), str) and isinstance(record["goalSource"], str):
                goals[(record["character"], record["goalSource"])] = 0

    quest_sources = {}
    for i, record in _records(state, "quests", errors):
        path = f"output.quests[{i}]"
        if not _fields(record, path, ("id", "title", "summary", "source"), errors):
            continue
        for field in ("title", "summary"):
            if field in record:
                _string(record[field], f"{path}.{field}", errors)
        if "source" in record:
            _source({"sourceRef": record["source"]}, f"{path}.source", "observation", refs, errors)
        if isinstance(record.get("id"), str):
            quest_sources[record["id"]] = record.get("source")

    used_quests = set()
    hook_fields = ("id", "character", "goalSource", "questIds", "proposal", "playerChoice", "possiblePayoff",
                   "longTermArc", "spotlight", "sourceRefs")
    for i, record in _records(state, "hooks", errors):
        path = f"output.hooks[{i}]"
        if not _complete(record, path, hook_fields, errors):
            continue
        for field in ("character", "goalSource", "proposal", "playerChoice", "possiblePayoff", "longTermArc", "spotlight"):
            _string(record[field], f"{path}.{field}", errors)
        quest_ids = _string_array(record["questIds"], f"{path}.questIds", errors, nonempty=True)
        cited = _string_array(record["sourceRefs"], f"{path}.sourceRefs", errors, nonempty=True)
        for j, reference in enumerate(cited):
            _source({"sourceRef": reference}, f"{path}.sourceRefs[{j}]", None, refs, errors)
        goal_key = (record["character"], record["goalSource"])
        if all(isinstance(part, str) for part in goal_key) and goal_key in goals:
            goals[goal_key] += 1
            if record["goalSource"] not in cited:
                errors.append(f"{path}.sourceRefs must include its goal source")
        else:
            errors.append(f"{path} must link an approved input character and goalSource")
        for quest_id in quest_ids:
            if quest_id not in quest_sources:
                errors.append(f"{path}.questIds {quest_id!r} is not a listed quest")
                continue
            used_quests.add(quest_id)
            if quest_sources[quest_id] not in cited:
                errors.append(f"{path}.sourceRefs must include the source of quest {quest_id!r}")
    for quest_id in quest_sources:
        if quest_id not in used_quests:
            errors.append(f"output.quests {quest_id!r} must be used by a hook")
    has_conflicts = isinstance(state.get("conflicts"), list) and bool(state["conflicts"])
    for (character, _), count in goals.items():
        if not 2 <= count <= 3 and not (count == 0 and has_conflicts):
            errors.append(f"output.hooks must offer two or three hooks per goal; {character!r} has {count}")
    _unique_ids((("output.quests", state.get("quests")), ("output.hooks", state.get("hooks"))), errors)


CONTINUITY_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
SHA_PATTERN = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
CONTINUITY_RECORDS = {
    "threads": (("id", "title", "status", "detail", "refs"), ("title", "detail"), ("open", "resolved", "unknown")),
    "npcs": (("id", "name", "status", "detail", "refs"), ("name", "detail"), None),
    "promises": (("id", "text", "status", "refs"), ("text",), ("open", "fulfilled", "unknown")),
    "decisions": (("id", "text", "status", "refs"), ("text",), ("unresolved", "decided", "unknown")),
    "timeline": (("id", "text", "inGameDate", "sourceDate", "refs"), ("text",), None),
    "facts": (("id", "text", "refs"), ("text",), None),
    "proposals": (("id", "text", "refs"), ("text",), None),
    "conflicts": (("id", "topic", "alternatives", "resolution"), ("topic",), None),
}


def _continuity_id(value, path, errors, nullable=False):
    if nullable and value is None:
        return
    if not isinstance(value, str) or not CONTINUITY_ID_PATTERN.fullmatch(value):
        errors.append(f"{path} must match [a-z0-9][a-z0-9-]{{0,63}}" + (" or be null" if nullable else ""))


def _continuity_refs(value, path, source_ids, errors):
    if not _array(value, path, errors):
        return
    if not value:
        errors.append(f"{path} must not be empty")
    seen = set()
    for i, ref in enumerate(value):
        ref_path = f"{path}[{i}]"
        if not _exact_fields(ref, ref_path, ("sourceId", "locator"), errors):
            continue
        if "locator" in ref:
            _string(ref["locator"], f"{ref_path}.locator", errors)
        source_id = ref.get("sourceId")
        if "sourceId" in ref and (not isinstance(source_id, str) or source_id not in source_ids):
            errors.append(f"{ref_path}.sourceId {source_id!r} is not a source in this state")
        pair = (source_id, ref.get("locator"))
        if all(isinstance(part, str) for part in pair):
            if pair in seen:
                errors.append(f"{ref_path} duplicates an earlier sourceId/locator pair")
            seen.add(pair)


def _check_continuity(state, refs, errors, *, sample, synthetic):
    kit = "continuity-dashboard"
    collections = ("sources",) + tuple(CONTINUITY_RECORDS)
    top = ("schemaVersion", "kit", "audience", "reviewStatus", "campaign", "snapshot", "updatedAt") + collections
    _exact_fields(state, "output", top, errors)
    _header(state, kit, errors, REVIEW_STATUSES)
    for name in collections:
        _array(state.get(name), f"output.{name}", errors)
    empty_board = all(isinstance(state.get(name), list) and not state[name] for name in collections)

    campaign = state.get("campaign")
    if _exact_fields(campaign, "output.campaign", ("id", "name"), errors):
        if "id" in campaign:
            _continuity_id(campaign["id"], "output.campaign.id", errors)
        if "name" in campaign:
            _string(campaign["name"], "output.campaign.name", errors, nullable=empty_board)
    snapshot = state.get("snapshot")
    snapshot_fields = ("id", "commit", "issueNumber", "issueUrl", "requestBody", "capturedAt")
    if _exact_fields(snapshot, "output.snapshot", snapshot_fields, errors):
        if "id" in snapshot:
            _continuity_id(snapshot["id"], "output.snapshot.id", errors, nullable=True)
        commit = snapshot.get("commit")
        if "commit" in snapshot and commit is not None and (not isinstance(commit, str) or not SHA_PATTERN.fullmatch(commit)):
            errors.append("output.snapshot.commit must be a full lowercase 40/64 hex SHA or null")
        if "issueNumber" in snapshot:
            _positive_int(snapshot["issueNumber"], "output.snapshot.issueNumber", errors, nullable=True)
        if "issueUrl" in snapshot:
            _string(snapshot["issueUrl"], "output.snapshot.issueUrl", errors, nullable=True)
        if "requestBody" in snapshot:
            body = snapshot["requestBody"]
            _string(body, "output.snapshot.requestBody", errors, nullable=True)
            if isinstance(body, str) and len(body) > 40000:
                errors.append("output.snapshot.requestBody must be at most 40,000 characters")
        if "capturedAt" in snapshot:
            _timestamp(snapshot["capturedAt"], "output.snapshot.capturedAt", errors, nullable=True)
    if "updatedAt" in state:
        _timestamp(state["updatedAt"], "output.updatedAt", errors, nullable=True)

    source_ids, pairs = set(), set()
    for i, record in _records(state, "sources", errors):
        path = f"output.sources[{i}]"
        if not _exact_fields(record, path, ("id", "path", "commit", "date"), errors):
            continue
        if isinstance(record.get("id"), str):
            source_ids.add(record["id"])
        file_path = record.get("path")
        if "path" in record:
            segments = file_path.split("/") if isinstance(file_path, str) else []
            if not isinstance(file_path, str) or not file_path.strip() or any(seg in {"", ".", ".."} for seg in segments):
                errors.append(f"{path}.path must be a relative path without empty, '.' or '..' segments")
        commit = record.get("commit")
        if "commit" in record and (not isinstance(commit, str) or not SHA_PATTERN.fullmatch(commit)):
            errors.append(f"{path}.commit must be a full lowercase 40/64 hex SHA")
        if "date" in record:
            _date(record["date"], f"{path}.date", errors, nullable=True)
        if isinstance(file_path, str) and isinstance(commit, str):
            if (file_path, commit) in pairs:
                errors.append(f"{path} duplicates an earlier source path/commit pair")
            pairs.add((file_path, commit))

    for name, (fields, strings, statuses) in CONTINUITY_RECORDS.items():
        for i, record in _records(state, name, errors):
            path = f"output.{name}[{i}]"
            if not _exact_fields(record, path, fields, errors):
                continue
            for field in strings:
                _string(record[field], f"{path}.{field}", errors)
            if statuses and record["status"] not in statuses:
                errors.append(f"{path}.status must be one of {', '.join(statuses)}")
            if name == "npcs":
                _string(record["status"], f"{path}.status", errors, nullable=True)
            if name == "timeline":
                _string(record["inGameDate"], f"{path}.inGameDate", errors, nullable=True)
                _date(record["sourceDate"], f"{path}.sourceDate", errors, nullable=True)
            if name == "conflicts":
                _string(record["resolution"], f"{path}.resolution", errors, nullable=True)
                alternatives = record["alternatives"]
                if _array(alternatives, f"{path}.alternatives", errors):
                    if len(alternatives) < 2:
                        errors.append(f"{path}.alternatives must contain at least two alternatives")
                    for j, alternative in enumerate(alternatives):
                        alt_path = f"{path}.alternatives[{j}]"
                        if _exact_fields(alternative, alt_path, ("text", "refs"), errors):
                            _string(alternative["text"], f"{alt_path}.text", errors)
                            _continuity_refs(alternative["refs"], f"{alt_path}.refs", source_ids, errors)
            else:
                _continuity_refs(record["refs"], f"{path}.refs", source_ids, errors)

    seen = set()
    for name in collections:
        for i, record in enumerate(state.get(name) if isinstance(state.get(name), list) else []):
            if not isinstance(record, dict) or "id" not in record:
                continue
            where = f"output.{name}[{i}].id"
            value = record["id"]
            _continuity_id(value, where, errors)
            if isinstance(value, str) and value in seen:
                errors.append(f"{where} duplicates ID {value!r}")
            elif isinstance(value, str):
                seen.add(value)


PLAYER_REVISION_PATTERN = re.compile(r"^body:[^;]+;last-comment:(?:none|[^@;]+@[^;]+)$")


def _check_dm_review(state, refs, errors, *, sample, synthetic):
    kit = "player-submissions-dm-review"
    _fields(state, "output", ("schemaVersion", "kit", "audience", "reviewStatus", "source", "submission",
                              "dmReview", "updatedAt"), errors)
    _header(state, kit, errors, {"draft", "sample"} if sample else {"draft"})
    source = state.get("source")
    source_fields = ("dmIssueNumber", "dmIssueUrl", "playerIssueUrl", "playerIssueNumber", "playerRevision",
                     "transferRevision", "revision")
    if _fields(source, "output.source", source_fields, errors) and all(field in source for field in source_fields):
        for field in ("dmIssueNumber", "playerIssueNumber"):
            _positive_int(source[field], f"output.source.{field}", errors)
        for field in ("dmIssueUrl", "playerIssueUrl", "transferRevision", "revision"):
            _string(source[field], f"output.source.{field}", errors)
        player_revision = source["playerRevision"]
        if player_revision != "unavailable" and (
            not isinstance(player_revision, str) or not PLAYER_REVISION_PATTERN.fullmatch(player_revision)
        ):
            errors.append(
                "output.source.playerRevision must be 'body:<timestamp>;last-comment:<id>@<timestamp>|none' or 'unavailable'"
            )
        expected = f"player:{source['playerIssueNumber']}@{player_revision};transfer:{source['transferRevision']}"
        if source["revision"] != expected:
            errors.append("output.source.revision must be 'player:<playerIssueNumber>@<playerRevision>;transfer:<transferRevision>'")
    submission = state.get("submission")
    submission_fields = ("session", "type", "character", "rulesVersion", "intent", "knownContext", "uncertainties")
    if _fields(submission, "output.submission", submission_fields, errors):
        for field in ("session", "character", "rulesVersion"):
            if field in submission:
                _string(submission[field], f"output.submission.{field}", errors, nullable=True)
        for field in ("type", "intent"):
            if field in submission:
                _string(submission[field], f"output.submission.{field}", errors)
        for field in ("knownContext", "uncertainties"):
            if field in submission:
                _string_array(submission[field], f"output.submission.{field}", errors)
    review = state.get("dmReview")
    review_fields = ("questionsToClarify", "possibleConsiderations", "playerFacingReplyDraft", "decisionOwner")
    if _fields(review, "output.dmReview", review_fields, errors):
        for field in ("questionsToClarify", "possibleConsiderations"):
            if field in review:
                _string_array(review[field], f"output.dmReview.{field}", errors)
        reply = review.get("playerFacingReplyDraft")
        if "playerFacingReplyDraft" in review:
            _string(reply, "output.dmReview.playerFacingReplyDraft", errors, nullable=True)
        if synthetic and isinstance(reply, str) and "SYNTHETIC_DM_ONLY_SENTINEL" in reply:
            errors.append("output.dmReview.playerFacingReplyDraft must not contain DM-only content")
        if review.get("decisionOwner") != "DM":
            errors.append("output.dmReview.decisionOwner must be 'DM'")
    _timestamp(state.get("updatedAt"), "output.updatedAt", errors)


KIT_CHECKS = {
    "character-arc-weaver": _check_arc_weaver,
    "continuity-dashboard": _check_continuity,
    "player-submissions-dm-review": _check_dm_review,
}


def read_output(case):
    """Parse a fixture output string/object, returning (state, errors)."""
    raw = case.get("rawOutput")
    if raw is not None:
        try:
            return json.loads(raw), []
        except (json.JSONDecodeError, TypeError) as error:
            return None, [f"output is invalid JSON: {error.msg if isinstance(error, json.JSONDecodeError) else error}"]
    return case.get("output"), []
