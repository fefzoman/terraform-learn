from collections import Counter
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labs.lab import LABS_BY_ID, PROVIDER_LABS, Lab, delivery_result, records, verify_snapshot, digest
from labs.replay import replay
from tools.build import curriculum


class CourseHTML(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.links = []
        self.references = []
        self.lessons = []
        self.format = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.links.append((attrs["href"], "data-sibling" in attrs))
        if tag == "article" and attrs.get("class") == "lesson":
            self.lessons.append(attrs["id"])
        for attr in ("src", "href"):
            if tag in {"link", "script", "img"} and attr in attrs:
                self.links.append((attrs[attr], False))
        for attr in ("aria-labelledby", "aria-describedby", "aria-controls", "for"):
            self.references.extend(attrs.get(attr, "").split())
        if "data-object" in attrs:
            self.format.append(attrs["data-source"])


class CourseTests(unittest.TestCase):
    def test_coverage(self):
        rows = curriculum()
        ids = [r[0].lower() for r in rows]
        self.assertEqual(ids, [f"tf{i:02}" for i in range(1, 19)])
        self.assertEqual([r[1] for r in rows], list("5555555777777788+8"))
        self.assertEqual(set(ids), set(LABS_BY_ID))
        self.assertEqual(set(ids), {p.stem for p in (ROOT / "chapters").glob("*.html")})
        make = (ROOT / "Makefile").read_text()
        offline = re.search(r"labs/lab.py (tf.*)", make).group(1).split()
        integration = re.search(r"labs/lab.py --providers (tf.*)", make).group(1).split()
        self.assertEqual(integration, [i for i in ids if i in PROVIDER_LABS])
        self.assertEqual(offline, [i for i in ids if i not in PROVIDER_LABS])

        page = (ROOT / "index.html").read_text()
        self.assertEqual(CourseHTML(page).lessons, ids)
        for i, ident in enumerate(ids):
            with self.subTest(lesson=ident):
                chapter = (ROOT / "chapters" / f"{ident}.html").read_text()
                self.assertIn(f'id="{ident}-lab"', chapter)
                self.assertIn("<summary>Worked answer</summary>", chapter)
                self.assertIn("labs/lab.py " + ("--providers " if ident in PROVIDER_LABS else "") + ident,
                              chapter)
                start = page.index(f'<nav class="sequence" aria-label="{ident.upper()} lesson order">')
                nav = page[start:page.index("</nav>", start)]
                self.assertIn(f'href="#{ids[i - 1] if i else "home"}"', nav)
                self.assertIn(f'href="#{ids[i + 1] if i + 1 < len(ids) else "assessment"}"', nav)

    def test_links_assets_fragments_and_accessible_labels(self):
        html = CourseHTML((ROOT / "index.html").read_text())
        self.assertEqual(len(html.ids), len(set(html.ids)))
        self.assertEqual(len(html.format), len(set(html.format)))
        self.assertLessEqual(set(html.references), set(html.ids))
        for href, optional in html.links:
            with self.subTest(href=href):
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    self.assertEqual(url.scheme, "https")
                    continue
                if not url.path:
                    self.assertIn(url.fragment, html.ids)
                    continue
                path = (ROOT / unquote(url.path)).resolve()
                self.assertEqual(optional, ROOT not in path.parents)
                if optional and not path.exists():
                    continue  # Sibling courses are not required for this one.
                self.assertTrue(path.is_file(), path)
                if url.fragment:
                    self.assertIn(path.suffix, {".html", ".htm"})
                    self.assertIn(url.fragment, CourseHTML(path.read_text()).ids)

    def test_lab_copy_excludes_runtime_files(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            source = path / "fixtures" / "tf01"
            source.mkdir(parents=True)
            (source / ".terraform").mkdir()
            for name in ("main.tf", ".terraform.lock.hcl", "terraform.tfstate",
                         "terraform.tfstate.backup", "reviewed.tfplan", "env.auto.tfvars"):
                (source / name).touch()
            with patch("labs.lab.LABS", source.parent):
                Lab(path / "run").copy("tf01")
            self.assertEqual({p.name for p in (path / "run").iterdir()}, {"main.tf", ".terraform.lock.hcl"})

    def test_record_fixtures_and_mutations(self):
        fixtures = ROOT / "labs/fixtures"
        self.assertTrue(records(fixtures / "records.txt"))
        self.assertFalse(records(fixtures / "duplicate.txt"))

        class Delivery:
            def __init__(self, body):
                self.read_bytes = lambda: body

        self.assertTrue(records(Delivery(b"103\n102\n101")))
        for payload in (b"101\n102\n102", b"101\n102\n", b"101\r\n102\r\n103\r\n",
                        b"101\n102\n103\n\n", b"101\n102\n103\x00", b""):
            self.assertFalse(records(Delivery(payload)))

    def test_delivery_exchange_and_window(self):
        fixtures = ROOT / "labs/fixtures"
        start = "2026-01-01T12:00:00Z"
        body = fixtures / "records.txt"
        self.assertEqual(delivery_result(body, "orders", start, "a02"),
                         json.loads((fixtures / "delivery-result.json").read_bytes()))
        for source, key, seen, expected in (
            ("orders", start, start, "good"),
            ("orders", start, "2026-01-01T12:09:59Z", "good"),
            ("orders", start, "2026-01-01T12:10:00Z", "bad"),
            ("orders", start, "2026-01-01T11:59:59Z", "bad"),
            ("orders", "2026-01-01T11:50:00Z", start, "bad"),
            ("stock", start, start, "bad"),
        ):
            self.assertEqual(delivery_result(body, "orders", start, "a02", (source, key, seen))
                             ["delivery_verdict"], expected)
        self.assertEqual(delivery_result(fixtures / "duplicate.txt", "orders", start, "a03",
                                        ("orders", start, start))["delivery_verdict"], "bad")

    def test_snapshot_identity_before_bytes(self):
        body = b'{"lineage": "root", "serial": 3}'
        checkpoint = dict(lineage="root", serial=3, digest=digest(body))
        verify_snapshot(body, checkpoint)
        for candidate, diagnostic in (
            (b'{"lineage": "other", "serial": 8}', "lineage"),
            (b'{"lineage": "root", "serial": 2}', "serial"),
            (body + b"\n", "bytes"),
        ):
            with self.assertRaisesRegex(AssertionError, f"snapshot {diagnostic} mismatch"):
                verify_snapshot(candidate, checkpoint)

    def test_standard_c_clone_link(self):
        links = CourseHTML((ROOT / "index.html").read_text()).links
        href = "../c-learn/lessons/29-file-records.html#record-contract"
        self.assertIn((href, True), links)
        self.assertFalse(any("../C-lern/" in href for href, _ in links))
        installed = ROOT.parent / "C-lern/lessons/29-file-records.html"
        fixture = installed.read_text() if installed.is_file() else '<h2 id="record-contract">Records</h2>'
        with TemporaryDirectory() as directory:
            parent = Path(directory)
            lesson = parent / "c-learn/lessons/29-file-records.html"
            lesson.parent.mkdir(parents=True)
            lesson.write_text(fixture)
            url = urlsplit(href)
            clone = parent / "terraform-learn"
            clone.mkdir()
            target = (clone / url.path).resolve()
            self.assertEqual(target, lesson.resolve())
            self.assertIn(url.fragment, CourseHTML(target.read_text()).ids)

    def test_replay_fixture_and_conflict_mutation(self):
        fixture = (ROOT / "labs/fixtures/replay.csv").read_text()
        self.assertEqual(replay(io.StringIO(fixture))[1:], (["a11", "a12", "a13"], ["a14"], 10, 55))
        mutated = fixture.replace("a14,99", "a14,1")
        self.assertNotEqual(replay(io.StringIO(mutated))[1:], (["a11", "a12", "a13"], ["a14"], 10, 55))
        self.assertEqual(Counter(row.split(",")[0] for row in fixture.splitlines()[1:]), {"orders": 14})
