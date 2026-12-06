#!/usr/bin/env python3
"""Look up D&D 5e rules content in the System Reference Document via the Open5e v2 API.

Only the openly licensed SRD documents are ever queried:
  --edition 2014 -> Open5e document "srd-2014" (System Reference Document 5.1)
  --edition 2024 -> Open5e document "srd-2024" (System Reference Document 5.2)

Output is JSON on stdout. Exit codes:
  0 results found, 1 no results, 2 usage error, 3 HTTP/network/timeout/response error.
"""

import argparse
import json
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.open5e.com/v2"
USER_AGENT = "awesome-dnd-copilot-srd-lookup/1.0 (+https://github.com/beardofedu/awesome-dnd-copilot)"

EXIT_OK = 0
EXIT_NO_RESULTS = 1
EXIT_USAGE = 2
EXIT_NETWORK = 3

EDITIONS = {
    "2014": {
        "document_key": "srd-2014",
        "document_name": "System Reference Document 5.1",
        "attribution": (
            "This work includes material taken from the System Reference Document 5.1 "
            "(\u201cSRD 5.1\u201d) by Wizards of the Coast LLC and available at "
            "https://dnd.wizards.com/resources/systems-reference-document. The SRD 5.1 is "
            "licensed under the Creative Commons Attribution 4.0 International License "
            "available at https://creativecommons.org/licenses/by/4.0/legalcode."
        ),
    },
    "2024": {
        "document_key": "srd-2024",
        "document_name": "System Reference Document 5.2",
        "attribution": (
            "This work includes material from the System Reference Document 5.2 "
            "(\u201cSRD 5.2\u201d) by Wizards of the Coast LLC, available at "
            "https://www.dndbeyond.com/srd. The SRD 5.2 is licensed under the Creative "
            "Commons Attribution 4.0 International License, available at "
            "https://creativecommons.org/licenses/by/4.0/legalcode."
        ),
    },
}

SOURCE_NOTE = (
    "Data retrieved from the Open5e API (https://open5e.com), an unaffiliated third-party "
    "service; it is not published or endorsed by Wizards of the Coast. Verify against the "
    "official SRD PDF when precision matters."
)

# Fields kept per endpoint (name, key, and api_url are always included).
FIELDS = {
    "spells": [
        "level", "school", "casting_time", "range_text", "duration", "concentration",
        "ritual", "verbal", "somatic", "material", "material_specified", "material_cost",
        "material_consumed", "attack_roll", "saving_throw_ability", "damage_roll",
        "damage_types", "classes", "desc", "higher_level",
    ],
    "creatures": [
        "size", "type", "alignment", "armor_class", "armor_detail", "hit_points",
        "hit_dice", "speed", "ability_scores", "saving_throws", "skill_bonuses",
        "resistances_and_immunities", "darkvision_range", "blindsight_range",
        "tremorsense_range", "truesight_range", "passive_perception", "languages",
        "challenge_rating", "experience_points", "traits", "actions",
    ],
    "conditions": ["desc"],
    "rules": ["ruleset", "desc"],
    "magicitems": ["category", "rarity", "requires_attunement", "attunement_detail", "desc"],
    "items": ["category", "cost", "weight", "weight_unit", "desc"],
    "weapons": [
        "damage_dice", "damage_type", "properties", "range", "long_range",
        "distance_unit", "is_simple", "is_improvised",
    ],
    "armor": [
        "category", "ac_display", "strength_score_required", "grants_stealth_disadvantage",
    ],
    "feats": ["type", "has_prerequisite", "prerequisite", "desc", "benefits"],
    "backgrounds": ["desc", "benefits"],
    "species": ["is_subspecies", "subspecies_of", "desc", "traits"],
    "classes": [
        "subclass_of", "hit_dice", "hit_points", "primary_abilities", "saving_throws",
        "caster_type", "desc", "features",
    ],
}
TYPES = sorted(FIELDS)

# API plumbing that adds noise to answers.
DROP_KEYS = {"crossreferences", "document", "icon", "illustration", "attacks"}


class SRDLookupError(Exception):
    """Raised for HTTP, network, timeout, or malformed-response failures."""


def record_url(endpoint, key):
    return "{}/{}/{}/".format(API_BASE, endpoint, urllib.parse.quote(str(key), safe=""))


def build_url(endpoint, params):
    query = dict(params)
    query["format"] = "json"
    return "{}/{}/?{}".format(API_BASE, endpoint, urllib.parse.urlencode(query))


def fetch_json(url, timeout):
    request = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
    except urllib.error.HTTPError as exc:
        raise SRDLookupError("HTTP {} {} from {}".format(exc.code, exc.reason, url))
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, (socket.timeout, TimeoutError)):
            raise SRDLookupError("Timed out after {}s contacting {}".format(timeout, url))
        raise SRDLookupError("Network error contacting {}: {}".format(url, exc.reason))
    except (socket.timeout, TimeoutError):
        raise SRDLookupError("Timed out after {}s contacting {}".format(timeout, url))
    except OSError as exc:
        raise SRDLookupError("Network error contacting {}: {}".format(url, exc))
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SRDLookupError("Invalid JSON from {}: {}".format(url, exc))
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise SRDLookupError("Unexpected response shape from {}".format(url))
    return data


def document_key_of(record):
    doc = record.get("document")
    if isinstance(doc, dict):
        return doc.get("key")
    return doc


def truncate(text, max_chars):
    text = text.strip()
    if max_chars and len(text) > max_chars:
        return text[:max_chars].rstrip() + " \u2026 [truncated; see api_url for full text]"
    return text


def simplify(value, max_chars):
    """Reduce nested API structures to readable values without inventing content."""
    if isinstance(value, str):
        return truncate(value, max_chars)
    if isinstance(value, list):
        return [simplify(item, max_chars) for item in value]
    if isinstance(value, dict):
        if "as_string" in value:
            return value["as_string"]
        keys = set(value) - DROP_KEYS
        if "name" in keys and keys <= {"name", "key"}:
            return value["name"]
        return {
            k: simplify(v, max_chars)
            for k, v in value.items()
            if k not in DROP_KEYS and not (k == "key" and "name" in value)
        }
    return value


def trim_record(endpoint, record, max_chars):
    out = {"name": record.get("name"), "key": record.get("key")}
    for field in FIELDS[endpoint]:
        if record.get(field) not in (None, "", [], {}):
            out[field] = simplify(record[field], max_chars)
    out["api_url"] = record_url(endpoint, record.get("key"))
    return out


def condition_for_edition(record, doc_key):
    """Open5e stores conditions in a shared 'core' document with one description per SRD."""
    for entry in record.get("descriptions") or []:
        if isinstance(entry, dict) and entry.get("document") == doc_key and entry.get("desc"):
            selected = dict(record)
            selected["desc"] = entry["desc"]
            return selected
    return None


def search(endpoint, name, doc_key, limit, timeout, fetch=fetch_json):
    """Exact name match first, then contains. Returns (match_type, records, queried_urls)."""
    needle = name.strip().lower()
    urls = []
    for match_type in ("exact", "contains"):
        lookup = "name__iexact" if match_type == "exact" else "name__icontains"
        if endpoint == "conditions":
            # Conditions have no per-SRD document filter and ignore icontains; filter locally.
            params = {"limit": 100}
            if match_type == "exact":
                params[lookup] = name
        else:
            # document__key__in is honored by every listed endpoint (document__key is not).
            params = {lookup: name, "document__key__in": doc_key, "limit": max(limit, 50)}
        url = build_url(endpoint, params)
        urls.append(url)
        data = fetch(url, timeout)
        matches = []
        for record in data["results"]:
            if not isinstance(record, dict):
                continue
            record_name = str(record.get("name") or "").lower()
            if match_type == "exact" and record_name != needle:
                continue
            if match_type == "contains" and needle not in record_name:
                continue
            if endpoint == "conditions":
                record = condition_for_edition(record, doc_key)
                if record is None:
                    continue
            elif document_key_of(record) != doc_key:
                # Never return non-SRD content, even if the API ignores a filter.
                continue
            matches.append(record)
        if matches:
            return match_type, matches[:limit], urls
    return None, [], urls


def _bounded(cast, minimum, inclusive=True):
    def convert(value):
        number = cast(value)
        if number < minimum or (not inclusive and number == minimum):
            raise argparse.ArgumentTypeError(
                "must be {} {}".format(">=" if inclusive else ">", minimum)
            )
        return number
    return convert


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description=(
            "Look up SRD 5.1 (2014) or SRD 5.2 (2024) content via the Open5e v2 API. "
            "Outputs JSON with CC BY 4.0 attribution."
        )
    )
    parser.add_argument(
        "--edition", required=True, choices=sorted(EDITIONS),
        help="Rules edition: 2014 (SRD 5.1) or 2024 (SRD 5.2). Required; no default.",
    )
    parser.add_argument("--type", required=True, choices=TYPES, dest="endpoint",
                        help="Kind of content to look up.")
    parser.add_argument("--limit", type=_bounded(int, 1), default=5,
                        help="Maximum results to return (default 5).")
    parser.add_argument("--timeout", type=_bounded(float, 0, inclusive=False), default=15.0,
                        help="Network timeout in seconds (default 15).")
    parser.add_argument("--max-chars", type=_bounded(int, 0), default=4000,
                        help="Truncate long text fields to this many characters (0 = no limit).")
    parser.add_argument("name", nargs="+", help="Name to look up, e.g. Grappled or 'Magic Missile'.")
    args = parser.parse_args(argv)
    args.name = " ".join(args.name).strip()
    if not args.name:
        parser.error("name must not be empty")
    return args


def main(argv=None, fetch=fetch_json):
    args = parse_args(argv)
    edition = EDITIONS[args.edition]
    doc_key = edition["document_key"]
    base = {
        "query": {"type": args.endpoint, "name": args.name},
        "edition": args.edition,
        "document": {"key": doc_key, "name": edition["document_name"]},
    }
    try:
        match_type, records, urls = search(
            args.endpoint, args.name, doc_key, args.limit, args.timeout, fetch=fetch
        )
    except SRDLookupError as exc:
        payload = dict(base, error=str(exc), results=[], source_note=SOURCE_NOTE)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        print("srd_lookup: error: {}".format(exc), file=sys.stderr)
        return EXIT_NETWORK

    if not records:
        message = (
            "No {} named or containing '{}' found in the {} ({}). It may not be part of the "
            "SRD (many subclasses, monsters, spells, and items appear only in non-SRD books). "
            "Do not guess its text."
        ).format(args.endpoint, args.name, edition["document_name"], doc_key)
        payload = dict(base, match="none", results=[], message=message,
                       queried_urls=urls, source_note=SOURCE_NOTE)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        print("srd_lookup: {}".format(message), file=sys.stderr)
        return EXIT_NO_RESULTS

    payload = dict(
        base,
        match=match_type,
        results=[trim_record(args.endpoint, r, args.max_chars) for r in records],
        attribution=edition["attribution"],
        source_note=SOURCE_NOTE,
    )
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
