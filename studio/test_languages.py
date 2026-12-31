import math
import unittest
from datetime import date
from unittest.mock import Mock, call, patch
from xml.etree import ElementTree as ET

from languages import collect, percentage, public_get, size_label
from ring import ring
from tech_stack import render_all


REPOS = "/users/Shrek696/repos?type=owner&per_page=100&page="


def repo(repo_id, name, **overrides):
    return {
        "id": repo_id,
        "name": name,
        "owner": {"login": "Shrek696"},
        "fork": False,
        "private": False,
        "visibility": "public",
        **overrides,
    }


class PublicGetTests(unittest.TestCase):
    @patch("os.environ", {"GH_TOKEN": "test-token"})
    @patch("languages.subprocess.run")
    def test_token_is_sent_only_via_stdin(self, run):
        run.return_value.stdout = b'{"Python": 1}\n200'

        self.assertEqual(public_get("/repos/Shrek696/example/languages"), {"Python": 1})

        run.assert_called_once()
        args = run.call_args.args[0]
        self.assertIn(("--header", "@-"), zip(args, args[1:]))
        self.assertNotIn("test-token", " ".join(args))
        self.assertEqual(run.call_args.kwargs["input"], b"Authorization: Bearer test-token\n")

    def test_missing_or_empty_token_uses_anonymous_request(self):
        for env in ({}, {"GH_TOKEN": ""}):
            with self.subTest(env=env), patch("os.environ", env), patch("languages.subprocess.run") as run:
                run.return_value.stdout = b"[]\n200"

                self.assertEqual(public_get(REPOS + "1"), [])

                run.assert_called_once()
                args = run.call_args.args[0]
                self.assertNotIn("@-", args)
                self.assertNotIn("Authorization:", " ".join(args))
                self.assertEqual(run.call_args.kwargs["input"], b"")


class CollectTests(unittest.TestCase):
    def test_paginates_filters_and_deduplicates_by_id(self):
        original = "/repos/Shrek696/dot.with-hyphen_2/languages"
        renamed = "/repos/Shrek696/renamed/languages"
        archived = "/repos/Shrek696/.github/languages"
        first_page = [
            repo(1, "dot.with-hyphen_2", languages_url="/unexpected"),
            repo(2, "private-flag", private=True),
            repo(3, "private-visibility", visibility="private"),
            repo(4, "internal-visibility", visibility="internal"),
            repo(6, "fork", fork=True),
            repo(7, "foreign-owner", owner={"login": "someone-else"}),
        ]
        first_page.extend(repo(i, f"excluded-{i}", fork=True) for i in range(200, 294))
        get = Mock(side_effect={
            REPOS + "1": first_page,
            REPOS + "2": [repo(1, "renamed"), repo(101, ".github", archived=True)],
            original: {"Python": 37, "HTML": 0},
            renamed: {"Python": 37, "HTML": 0},
            archived: {},
        }.__getitem__)

        self.assertEqual(collect(get), (2, {"Python": 37}))
        paths = [entry.args[0] for entry in get.call_args_list]
        self.assertEqual(paths[0], REPOS + "1")
        self.assertEqual(len(set(paths) & {original, renamed}), 1)
        selected = original if original in paths else renamed
        self.assertCountEqual(get.call_args_list, [
            call(REPOS + "1"), call(REPOS + "2"), call(selected), call(archived),
        ])

    def test_ambiguous_metadata_aborts_before_reading_any_language(self):
        complete = repo(1, "unknown")
        ambiguous = [{k: v for k, v in complete.items() if k != field}
                     for field in ("private", "fork", "visibility", "owner", "id")]
        ambiguous.extend([repo(1, "unknown", private=0), repo(1, "unknown", fork=None)])
        for item in ambiguous:
            get = Mock(return_value=[item])
            with self.subTest(item=item), self.assertRaises(ValueError):
                collect(get)
            get.assert_called_once_with(REPOS + "1")

    def test_public_snapshot_totals(self):
        language_rows = [
            {"CSS": 1021, "JavaScript": 1017, "HTML": 435},
            {"HTML": 278},
            {"TypeScript": 363408, "Rust": 308538, "CSS": 30731, "JavaScript": 8614, "HTML": 354},
            {"CSS": 15793, "JavaScript": 5917, "HTML": 4576},
            {"Python": 2858},
            {"Python": 33762},
            {"JavaScript": 399457, "CSS": 43844, "HTML": 8169},
            {"Python": 3404},
        ]
        repositories = [repo(i, f"example-{i}") for i in range(1, 9)]
        responses = {REPOS + "1": repositories}
        for repository, row in zip(repositories, language_rows):
            responses[f"/repos/Shrek696/{repository['name']}/languages"] = row

        count, totals = collect(responses.__getitem__)

        self.assertEqual(count, 8)
        self.assertEqual(totals, {
            "Rust": 308_538,
            "CSS": 91_389,
            "JavaScript": 415_005,
            "HTML": 13_812,
            "Python": 40_024,
            "TypeScript": 363_408,
        })
        self.assertEqual(sum(totals.values()), 1_232_176)
        shares = [percentage(count, sum(totals.values())) for count in sorted(totals.values(), reverse=True)]
        self.assertEqual(shares, ["33.68%", "29.49%", "25.04%", "7.42%", "3.25%", "1.12%"])
        self.assertEqual(size_label(sum(totals.values())), "1.23 MB")

    def test_empty_listing(self):
        get = Mock(return_value=[])

        self.assertEqual(collect(get), (0, {}))
        get.assert_called_once_with(REPOS + "1")

    def test_invalid_public_names_fail_before_language_lookup(self):
        invalid_names = (
            "", ".", "..", "../foreign", "two/parts", "two\\parts", "two%2Fparts",
            "name?query", "name#fragment", "two words", "name\n", None, 42,
        )
        for name in invalid_names:
            with self.subTest(name=name):
                get = Mock(side_effect={REPOS + "1": [repo(1, name)]}.__getitem__)

                with self.assertRaises(ValueError):
                    collect(get)

                get.assert_called_once_with(REPOS + "1")

    def test_invalid_public_name_on_duplicate_id_still_fails(self):
        responses = {
            REPOS + "1": [repo(1, "example"), repo(1, "bad/name")],
            "/repos/Shrek696/example/languages": {"Python": 12},
        }

        with self.assertRaises(ValueError):
            collect(responses.__getitem__)

    def test_invalid_repository_page(self):
        for result in ({}, "[]", None):
            with self.subTest(result=result), self.assertRaises(ValueError):
                collect({REPOS + "1": result}.__getitem__)

    def test_invalid_language_response(self):
        listing = [repo(1, "example")]
        endpoint = "/repos/Shrek696/example/languages"
        invalid_responses = [[], "{}", None, {"message": "Rate limit exceeded"}]
        invalid_responses.extend(
            {"Python": 12, "HTML": count}
            for count in (-1, 1.5, 2.0, True, False, "12", None, [], {})
        )
        for result in invalid_responses:
            with self.subTest(result=result), self.assertRaises(ValueError):
                collect({REPOS + "1": listing, endpoint: result}.__getitem__)

    def test_request_failure_propagates(self):
        endpoint = "/repos/Shrek696/example/languages"
        error = TimeoutError("language request timed out")
        get = Mock(side_effect=[[repo(1, "example")], error])

        with self.assertRaises(TimeoutError) as raised:
            collect(get)

        self.assertIs(raised.exception, error)
        self.assertEqual(get.call_args_list, [call(REPOS + "1"), call(endpoint)])


class FormattingTests(unittest.TestCase):
    def test_percentage(self):
        for count, total, expected in (
            (0, 0, "0.00%"),
            (0, 3, "0.00%"),
            (1, 3, "33.33%"),
            (2, 3, "66.67%"),
            (1, 10_000, "0.01%"),
            (1, 11_000, "<0.01%"),
            (3, 3, "100.00%"),
        ):
            with self.subTest(count=count, total=total):
                self.assertEqual(percentage(count, total), expected)

    def test_size_label(self):
        for total, expected in (
            (0, "0 B"),
            (999, "999 B"),
            (1_234, "1.23 kB"),
            (1_236_000, "1.24 MB"),
        ):
            with self.subTest(total=total):
                self.assertEqual(size_label(total), expected)


class DashboardTests(unittest.TestCase):
    def test_ring_boundaries_use_raw_cumulative_bytes(self):
        counts = [415005, 363408, 308538, 91389, 40024, 13812]
        chart = ET.fromstring(ring([("name", amount, "#aaaaaa") for amount in counts]))
        paths = chart.findall(".//path")
        self.assertEqual(len(paths), len(counts))
        for i, path in enumerate(paths):
            x, y = map(float, path.get("d").split("A")[0][1:].split())
            angle = 2 * math.pi * sum(counts[:i]) / sum(counts)
            self.assertAlmostEqual(x, 144 * math.sin(angle), delta=0.00051)
            self.assertAlmostEqual(y, -144 * math.cos(angle), delta=0.00051)

    def test_dominant_and_single_language_keep_a_full_ring(self):
        big = ("A", 10**10, "#ffffff")
        self.assertIn("1</text>", ring([big]))
        self.assertIn("language</text>", ring([big]))
        chart = ET.fromstring(ring([big, ("B", 1, "#777777")]))
        self.assertEqual(chart.find(".//path").get("d").count("A144"), 2)

    def test_all_layouts_escape_labels_and_preserve_values(self):
        totals = {"X & Y": 3, "C++": 2, "<label>": 1}
        output = render_all(2, totals, date(2026, 12, 20))
        self.assertEqual(len(output), 4)
        for name, svg in output.items():
            with self.subTest(name=name):
                root = ET.fromstring(svg)
                labels = [element.text for element in root.findall(".//{*}text")]
                for expected in [*totals, "50.00%", "33.33%", "16.67%", "20 Dec 2026"]:
                    self.assertIn(expected, labels)
                self.assertEqual("@keyframes" in svg, not name.startswith("still/"))
                self.assertEqual("prefers-reduced-motion" in svg, not name.startswith("still/"))
                self.assertNotRegex(svg, r"<(?:script|foreignObject|animate)\b")

    def test_empty_snapshot_cannot_replace_the_last_success(self):
        with self.assertRaises(ValueError):
            render_all(8, {}, date.today())
