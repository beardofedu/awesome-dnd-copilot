import io
import json
import os
import socket
import sys
import unittest
import urllib.error
import urllib.parse
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import srd_lookup  # noqa: E402

SRD_2014 = {"name": "System Reference Document 5.1", "key": "srd-2014"}
SRD_2024 = {"name": "System Reference Document 5.2", "key": "srd-2024"}
OTHER_DOC = {"name": "Tome of Beasts", "key": "tob"}

GRAPPLED = {
    "key": "grappled",
    "name": "Grappled",
    "document": {"name": "5e Core Concepts", "key": "core"},
    "descriptions": [
        {"desc": "A5E text.", "document": "a5e-ag", "gamesystem": "a5e"},
        {"desc": "2014 grappled text.", "document": "srd-2014", "gamesystem": "5e-2014"},
        {"desc": "2024 grappled text.", "document": "srd-2024", "gamesystem": "5e-2024"},
    ],
}


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


def respond(results_for):
    """Build a urlopen replacement that answers by parsed query parameters."""
    calls = []

    def fake_urlopen(request, timeout=None):
        url = request.full_url
        calls.append(url)
        parsed = urllib.parse.urlparse(url)
        params = dict(urllib.parse.parse_qsl(parsed.query))
        endpoint = parsed.path.rstrip("/").split("/")[-1]
        results = results_for(endpoint, params)
        body = json.dumps({"count": len(results), "next": None, "previous": None,
                           "results": results})
        return FakeResponse(body.encode("utf-8"))

    return fake_urlopen, calls


def run(argv, fake_urlopen):
    out, err = io.StringIO(), io.StringIO()
    with mock.patch("urllib.request.urlopen", fake_urlopen), \
            redirect_stdout(out), redirect_stderr(err):
        code = srd_lookup.main(argv)
    return code, json.loads(out.getvalue()), err.getvalue()


class EditionMappingTests(unittest.TestCase):
    def test_editions_map_only_to_srd_documents(self):
        self.assertEqual(srd_lookup.EDITIONS["2014"]["document_key"], "srd-2014")
        self.assertEqual(srd_lookup.EDITIONS["2024"]["document_key"], "srd-2024")
        self.assertEqual(set(srd_lookup.EDITIONS), {"2014", "2024"})

    def test_query_uses_document_filter_for_edition(self):
        def results(endpoint, params):
            return [{"key": "srd-2024_fireball", "name": "Fireball", "document": SRD_2024,
                     "level": 3, "desc": "Boom."}]

        fake, calls = respond(results)
        code, data, _ = run(["--edition", "2024", "--type", "spells", "Fireball"], fake)
        self.assertEqual(code, 0)
        params = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(calls[0]).query))
        self.assertEqual(params["document__key__in"], "srd-2024")
        self.assertEqual(params["name__iexact"], "Fireball")
        self.assertEqual(data["document"], {"key": "srd-2024", "name": SRD_2024["name"]})
        self.assertEqual(data["results"][0]["api_url"],
                         "https://api.open5e.com/v2/spells/srd-2024_fireball/")

    def test_records_from_other_documents_are_discarded(self):
        def results(endpoint, params):
            return [
                {"key": "srd-2024_longsword", "name": "Longsword", "document": SRD_2024},
                {"key": "srd_longsword", "name": "Longsword", "document": SRD_2014},
                {"key": "tob_longsword", "name": "Longsword", "document": OTHER_DOC},
            ]

        fake, _ = respond(results)
        code, data, _ = run(["--edition", "2014", "--type", "weapons", "Longsword"], fake)
        self.assertEqual(code, 0)
        self.assertEqual([r["key"] for r in data["results"]], ["srd_longsword"])

    def test_condition_description_selected_by_edition(self):
        fake, _ = respond(lambda endpoint, params: [GRAPPLED])
        for edition, expected in (("2014", "2014 grappled text."),
                                  ("2024", "2024 grappled text.")):
            code, data, _ = run(["--edition", edition, "--type", "conditions", "grappled"], fake)
            self.assertEqual(code, 0)
            self.assertEqual(data["results"][0]["desc"], expected)


class RefusalTests(unittest.TestCase):
    def assert_usage_error(self, argv):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()), \
                mock.patch("urllib.request.urlopen") as urlopen:
            with self.assertRaises(SystemExit) as ctx:
                srd_lookup.main(argv)
        self.assertEqual(ctx.exception.code, 2)
        urlopen.assert_not_called()

    def test_edition_is_required(self):
        self.assert_usage_error(["--type", "spells", "Fireball"])

    def test_unsupported_edition_refused(self):
        self.assert_usage_error(["--edition", "a5e", "--type", "spells", "Fireball"])

    def test_unsupported_type_refused(self):
        self.assert_usage_error(["--edition", "2024", "--type", "documents", "srd-2024"])


class SearchBehaviorTests(unittest.TestCase):
    def test_exact_then_contains_fallback(self):
        def results(endpoint, params):
            if "name__iexact" in params:
                return []
            return [{"key": "srd_magic-missile", "name": "Magic Missile", "document": SRD_2014},
                    {"key": "srd_magic-mouth", "name": "Magic Mouth", "document": SRD_2014}]

        fake, calls = respond(results)
        code, data, _ = run(["--edition", "2014", "--type", "spells", "missile"], fake)
        self.assertEqual(code, 0)
        self.assertEqual(data["match"], "contains")
        self.assertEqual([r["name"] for r in data["results"]], ["Magic Missile"])
        self.assertEqual(len(calls), 2)
        self.assertIn("name__icontains=missile", calls[1])

    def test_exact_match_skips_contains_query(self):
        fake, calls = respond(lambda endpoint, params: [GRAPPLED])
        code, data, _ = run(["--edition", "2024", "--type", "conditions", "Grappled"], fake)
        self.assertEqual((code, data["match"], len(calls)), (0, "exact", 1))

    def test_no_results(self):
        fake, calls = respond(lambda endpoint, params: [])
        code, data, err = run(["--edition", "2024", "--type", "creatures", "Beholder"], fake)
        self.assertEqual(code, srd_lookup.EXIT_NO_RESULTS)
        self.assertEqual(data["results"], [])
        self.assertEqual(data["match"], "none")
        self.assertIn("Do not guess", data["message"])
        self.assertIn("Beholder", err)
        self.assertEqual(len(calls), 2)

    def test_limit_applied(self):
        def results(endpoint, params):
            return [{"key": "srd_k%d" % i, "name": "Wolf %d" % i, "document": SRD_2014}
                    for i in range(10)]

        fake, _ = respond(results)
        code, data, _ = run(["--edition", "2014", "--type", "creatures", "--limit", "3",
                             "wolf"], fake)
        self.assertEqual((code, len(data["results"])), (0, 3))


class ErrorHandlingTests(unittest.TestCase):
    def assert_network_failure(self, side_effect, expected_text):
        with mock.patch("urllib.request.urlopen", side_effect=side_effect):
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = srd_lookup.main(["--edition", "2014", "--type", "rules", "Grappling"])
        data = json.loads(out.getvalue())
        self.assertEqual(code, srd_lookup.EXIT_NETWORK)
        self.assertEqual(data["results"], [])
        self.assertIn(expected_text, data["error"])
        self.assertNotIn("attribution", data)
        self.assertIn("srd_lookup: error:", err.getvalue())

    def test_url_error(self):
        self.assert_network_failure(urllib.error.URLError("name resolution failed"),
                                    "Network error")

    def test_http_error(self):
        error = urllib.error.HTTPError("https://api.open5e.com", 503, "Service Unavailable",
                                       None, None)
        self.assert_network_failure(error, "HTTP 503")

    def test_timeout(self):
        self.assert_network_failure(socket.timeout("timed out"), "Timed out")

    def test_invalid_json(self):
        self.assert_network_failure(lambda *a, **k: FakeResponse(b"<html>down</html>"),
                                    "Invalid JSON")


class AttributionTests(unittest.TestCase):
    def test_attribution_matches_edition(self):
        def results(endpoint, params):
            doc = SRD_2014 if params.get("document__key__in") == "srd-2014" else SRD_2024
            return [{"key": "x", "name": "Grappling", "document": doc["key"], "desc": "Rule."}]

        fake, _ = respond(results)
        for edition, srd in (("2014", "SRD 5.1"), ("2024", "SRD 5.2")):
            code, data, _ = run(["--edition", edition, "--type", "rules", "Grappling"], fake)
            self.assertEqual(code, 0)
            self.assertIn("This work includes material", data["attribution"])
            self.assertIn(srd, data["attribution"])
            self.assertIn("Creative Commons Attribution 4.0", data["attribution"])
            self.assertIn("unaffiliated third-party", data["source_note"])


if __name__ == "__main__":
    unittest.main()
