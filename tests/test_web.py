import importlib.util
import io
import json
import random
import socket
import ssl
import tempfile
import threading
import time
import unittest
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from negativespace import web

needs_pypdf = unittest.skipUnless(importlib.util.find_spec("pypdf"), "pypdf is optional and not installed")


def pdf(*pages, extra=b""):
    """A small PDF with one line of text on each page."""
    kids = " ".join(f"{4 + 2 * i} 0 R" for i in range(len(pages)))
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode(),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, text in enumerate(pages):
        draw = f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET".encode() if text else b""
        objects += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 200] /Contents {5 + 2 * i} 0 R "
                    "/Resources << /Font << /F1 3 0 R >> >> >>".encode(),
                    b"<< /Length %d >>\nstream\n%s\nendstream" % (len(draw), draw)]
    out, places = b"%PDF-1.4\n", []
    for n, body in enumerate(objects, 1):
        places.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (n, body)
    table = b"".join(b"%010d 00000 n \n" % p for p in places)
    return out + b"xref\n0 %d\n0000000000 65535 f \n%strailer\n<< /Size %d /Root 1 0 R %s >>\nstartxref\n%d\n%%%%EOF" % (
        len(objects) + 1, table, len(objects) + 1, extra, len(out))

FILLER = " Background text about tax offices, forms, invoices, records, returns, deadlines, traders, imports, " \
         "exports, services, goods, periods, penalties, refunds, groups, registration and other matters."


def page(url, text, score=0.5):
    """Each address gets the filler words in its own order, so two pages are not copies of each other."""
    words = FILLER.split()[2:]
    random.Random(url).shuffle(words)
    return {"url": url, "title": "Page", "score": score, "raw_content": f"{text} Background text {' '.join(words)}"}


class FakeLLM:
    """Answers each step by the shape it asks for. `says` maps text on a page to (answer, quote)."""

    def __init__(self, says, groups=None, kind="company", as_of=""):
        self.says, self.groups, self.kind, self.as_of = says, groups, kind, as_of

    differ = "unsure"

    def ask(self, prompt, schema):
        if schema is web.QUERIES:
            return {"queries": ["vat rate"]}
        if schema is web.LABELS:
            addresses = prompt.split("Addresses:\n")[1].splitlines()
            return {"kinds": ["official" if "tax.gov.ae" in a else self.kind for a in addresses]}
        if schema is web.FINDING:
            for marker, (answer, quote) in self.says.items():
                if marker in prompt:
                    return {"found": True, "answer": answer, "quote": quote, "as_of": self.as_of}
            return {"found": False, "answer": "", "quote": "", "as_of": ""}
        return {"groups": self.groups, "differ": self.differ}


FIVE = ("5%", "The standard VAT rate is 5 percent")
TEN = ("10%", "The standard VAT rate is 10 percent")


class Web(unittest.TestCase):
    def run_web(self, pages, says, groups=None, kind="company", live=None):
        live = {p["url"]: "" for p in pages} | (live or {})
        return web.ask_web("What is the VAT rate?", FakeLLM(says, groups, kind), lambda q: pages, live.get)

    def test_two_sites_that_agree_are_supported(self):
        r = self.run_web([page("https://a.com/x", FIVE[1]), page("https://b.com/y", FIVE[1])], {FIVE[1]: FIVE},
                         [{"answer": "5%", "sources": [1, 2]}])
        self.assertEqual(r["verdict"], "SUPPORTED")

    def test_sites_that_disagree_are_disputed_and_official_comes_first(self):
        r = self.run_web([page("https://a.com/x", TEN[1], 0.9), page("https://tax.gov.ae/y", FIVE[1], 0.1)],
                         {FIVE[1]: FIVE, TEN[1]: TEN},
                         [{"answer": "10%", "sources": [2]}, {"answer": "5%", "sources": [1]}])
        self.assertEqual(r["verdict"], "DISPUTED")
        self.assertEqual(r["groups"][0]["answer"], "5%")

    def test_one_site_is_enough_only_when_official(self):
        self.assertEqual(self.run_web([page("https://a.com", FIVE[1])], {FIVE[1]: FIVE})["verdict"], "UNCONFIRMED")
        self.assertEqual(self.run_web([page("https://tax.gov.ae", FIVE[1])], {FIVE[1]: FIVE})["verdict"], "SUPPORTED")

    def test_official_label_alone_or_unrelated_government_site_is_not_enough(self):
        lookalike = self.run_web([page("https://tax-gov.com", FIVE[1])], {FIVE[1]: FIVE}, kind="official")
        unrelated = self.run_web([page("https://health.gov.ng", FIVE[1])], {FIVE[1]: FIVE}, kind="unknown")
        self.assertEqual((lookalike["verdict"], unrelated["verdict"]), ("UNCONFIRMED", "UNCONFIRMED"))

    def test_older_answer_is_set_aside_only_when_dates_show_it(self):
        def verdict(*as_of, old=True):
            s = [{"answer": str(i), "kind": "news", "site": f"s{i}.com", "as_of": d} for i, d in enumerate(as_of)]
            return web.decide([{"answer": "new", "sources": [1, 2], "outdated": False},
                               {"answer": "old", "sources": [3], "outdated": old}], s)
        self.assertEqual(verdict("2026-10", "", "2024-01-05")[0], "SUPPORTED")
        self.assertTrue(verdict("2026-10", "", "2024-01-05")[1][1]["outdated"])
        for case in (("2026-10", "", ""), ("2024", "", "2026"), ("2026-10", "", "2026"), ("", "", "2024")):
            self.assertEqual(verdict(*case)[0], "DISPUTED", case)
        self.assertEqual(verdict("2026-10", "", "2024", old=False)[0], "DISPUTED")

    def test_made_up_quote_is_dropped(self):
        r = self.run_web([page("https://a.com", FIVE[1])], {FIVE[1]: ("7%", "The standard VAT rate is 7 percent")})
        self.assertEqual((r["verdict"], r["sources"]), ("NOT FOUND", []))

    def test_one_page_per_site_and_at_most_five_sites(self):
        pages = [page("https://a.com/1", "one", 0.9), page("https://www.a.com/2", "two", 0.8)]
        pages += [page(f"https://s{i}.com", "x") for i in range(8)]
        sites = [p["site"] for p in web.choose("q", pages, FakeLLM({}))]
        self.assertEqual((len(sites), len(set(sites)), sites.count("a.com")), (5, 5, 1))

    def test_live_page_replaces_the_old_saved_copy(self):
        url = "https://a.com/x"
        r = self.run_web([page(url, TEN[1])], {FIVE[1]: FIVE, TEN[1]: TEN}, live={url: FIVE[1] + FILLER})
        self.assertEqual((r["sources"][0]["answer"], r["sources"][0]["live"]), ("5%", True))
        old = self.run_web([page(url, TEN[1])], {TEN[1]: TEN})
        self.assertFalse(old["sources"][0]["live"])
        self.assertIn("no date, saved copy", web.report(old))

    def test_another_page_of_the_site_is_tried_but_the_site_counts_once(self):
        pages = [page("https://a.com/search", "nothing", 0.9), page("https://a.com/rate", FIVE[1], 0.8),
                 page("https://a.com/more", FIVE[1], 0.7)]
        r = self.run_web(pages, {FIVE[1]: FIVE})
        self.assertEqual(([s["url"] for s in r["sources"]], r["verdict"]), (["https://a.com/rate"], "UNCONFIRMED"))

    def test_page_text_leaves_out_code(self):
        self.assertEqual(web.visible("<style>x</style><p>Rate <b>5</b>%</p><script>bad()</script><p>End</p>"), "Rate 5%\nEnd")

    def test_short_quote_needs_the_number_in_the_answer(self):
        def verdict(answer, quote):
            return self.run_web([page("https://a.com", "v26.15.1Latest LTS")], {"Latest LTS": (answer, quote)})["verdict"]
        self.assertEqual(verdict("26.15.1", "v26.15.1Latest LTS"), "UNCONFIRMED")
        for answer, quote in (("24.15.0", "v26.15.1Latest LTS"), ("26.15.1", "Latest LTS"), ("26.15.2", "v26.15.2 LTS")):
            self.assertEqual(verdict(answer, quote), "NOT FOUND", (answer, quote))

    def test_lookalike_addresses_are_not_government(self):
        for host, real in {"mof.gov.ae": True, "u.ae": False, "gov.ae.evil.com": False, "mygov.com": False,
                           "irs.gov": True, "notgovernment.ae": False}.items():
            self.assertEqual(bool(web.GOVERNMENT.search(host)), real, host)

    def test_source_left_out_of_the_comparison_still_counts(self):
        s = [{"answer": a, "kind": "news", "site": "s.com", "as_of": ""} for a in ("5%", "10%")]
        self.assertEqual(web.decide([{"answer": "5%", "sources": [1, 9]}], s)[0], "DISPUTED")

    def test_nothing_found_and_saved_file_has_no_page_text(self):
        self.assertEqual(self.run_web([], {})["verdict"], "NOT FOUND")
        r = self.run_web([page("https://a.com", FIVE[1])], {FIVE[1]: FIVE})
        with tempfile.TemporaryDirectory() as d:
            saved = web.save(r, Path(d)).read_text(encoding="utf-8")
        self.assertNotIn("Background text", saved)
        self.assertIn(FIVE[1], web.report(r))

    def test_date_is_kept_only_when_its_year_is_on_the_page(self):
        def as_of(date, text):
            place = {"site": "a.com", "title": "Page", "text": FIVE[1] + text + FILLER}
            return web.read("What is the VAT rate?", place, FakeLLM({FIVE[1]: FIVE}, as_of=date), "2026-12-23")["as_of"]
        self.assertEqual(as_of("2024-03", " since March 2024."), "2024-03")
        for date, text in (("2026-12-23", " today."), ("2026", " order 120261."), ("March 2024", " since March 2024."), ("", " 2024")):
            self.assertEqual(as_of(date, text), "", (date, text))

    def test_lone_weak_source_is_shown_but_does_not_dispute(self):
        def decide(*groups, old=()):
            """Each group is a list of (kind, site) or (kind, site, date)."""
            sources, made = [], []
            for n, g in enumerate(groups):
                made.append({"answer": f"g{n}", "sources": list(range(len(sources) + 1, len(sources) + len(g) + 1)), "outdated": n in old})
                sources += [{"answer": f"g{n}", "kind": s[0], "site": s[1], "as_of": (*s, "")[2]} for s in g]
            verdict, out = web.decide(made, sources)
            return verdict, [(g["answer"], g["weaker"], g["outdated"]) for g in out]
        gov, body = ("official", "tax.gov.ae"), ("official", "python.org")
        for weak in (("forum", "f.com"), ("unknown", "u.com")):
            self.assertEqual(decide([weak], [gov]), ("SUPPORTED", [("g1", False, False), ("g0", True, False)]))
            self.assertEqual(decide([weak], [body])[0], "UNCONFIRMED")
            self.assertEqual(decide([weak], [("news", "a.com"), ("company", "b.com")])[0], "SUPPORTED")
            self.assertEqual(decide([weak], [("news", "a.com")])[0], "DISPUTED")
            self.assertEqual(decide([weak], [("forum", "g.com")])[0], "DISPUTED")
            self.assertEqual(decide([weak, ("forum", "g.com")], [gov])[0], "DISPUTED")
            newer = decide([(*weak, "2026")], [(*gov, "2024")], old=(1,))
            self.assertEqual(newer, ("SUPPORTED", [("g1", False, False), ("g0", True, False)]))
        self.assertEqual(decide([gov], [body])[0], "DISPUTED")
        self.assertEqual(decide([gov], [("company", "c.com")])[0], "DISPUTED")

    def test_copies_count_as_one_site(self):
        same = "Same words on both sites. " + FILLER
        for text_a, text_b, quote, verdict in (
                (same, same, FIVE[1], "UNCONFIRMED"),  # the same page text
                ("", "", FIVE[1] + " in the whole country", "UNCONFIRMED"),  # other text, the same long quote
                ("", "", FIVE[1], "SUPPORTED")):  # a short quote can be the same by chance
            pages = [page("https://a.com", quote + text_a), page("https://b.com", quote + text_b)]
            if text_a:
                pages = [{**p, "raw_content": quote + same} for p in pages]
            r = self.run_web(pages, {FIVE[1]: (FIVE[0], quote)}, [{"answer": "5%", "sources": [1, 2]}])
            self.assertEqual((r["verdict"], len(r["sources"])), (verdict, 2), quote)
            self.assertEqual("b.com, same text as a.com" in web.report(r), verdict == "UNCONFIRMED")
            self.assertNotIn("passages", json.dumps(r))

    def test_copies_of_a_weak_source_stay_weak_and_a_government_copy_still_counts(self):
        def source(kind, name, copy=""):
            return {"answer": "x", "kind": kind, "site": name, "as_of": "", "same_text_as": copy}
        groups = [{"answer": "a", "sources": [1]}, {"answer": "b", "sources": [2, 3]}]
        weak = [source("official", "tax.gov.ae"), source("unknown", "b.com"), source("forum", "c.com", "b.com")]
        self.assertEqual(web.decide(groups, weak)[0], "SUPPORTED")
        both = [source("news", "a.com"), source("official", "tax.gov.ae", "a.com")]
        self.assertEqual(web.decide([{"answer": "a", "sources": [1, 2]}], both)[0], "SUPPORTED")

    def test_answers_for_different_situations_depend(self):
        def verdict(*groups, differ="different situations", kind="official", site="gov.ae"):
            s = [{"answer": a, "kind": kind, "site": f"s{i}.{site}", "as_of": ""} for i, (a, _) in enumerate(groups)]
            made = [{"answer": a, "sources": [i], "applies_to": w} for i, (a, w) in enumerate(groups, 1)]
            return web.decide(made, s, differ)[0]
        cars, bikes = ("18 for a car", "cars"), ("17 for a motorcycle", "motorcycles")
        self.assertEqual(verdict(cars, bikes), "DEPENDS")
        self.assertEqual(verdict(cars, bikes, kind="company"), "UNCONFIRMED")
        for differ in ("contradict", "unsure"):
            self.assertEqual(verdict(cars, bikes, differ=differ), "DISPUTED")
        for a, b in ((cars, ("17 for a motorcycle", "")), (cars, ("17 for a motorcycle", "Cars")),
                     (("Version 3.15.3", "Python"), ("Version 3.14", "stable")), (("5%", "goods"), ("10%", "services"))):
            self.assertEqual(verdict(a, b), "DISPUTED", (a, b))

    def test_depends_shows_every_answer_and_its_situation(self):
        llm = FakeLLM({FIVE[1]: FIVE, "Food": ("Food is free", "Food has a VAT rate of zero")},
                      [{"answer": "Goods pay 5%", "sources": [1], "applies_to": "most goods"},
                       {"answer": "Food is free", "sources": [2], "applies_to": "food"}], kind="official")
        llm.differ = "different situations"
        pages = [page("https://tax.gov.ae", FIVE[1], 0.9), page("https://food.gov.ae", "Food has a VAT rate of zero")]
        text = web.report(web.ask_web("What is the VAT rate?", llm, lambda q: pages, lambda url: ""))
        for part in ("Verdict: DEPENDS", "Goods pay 5%\n  Applies to: most goods", "Food is free\n  Applies to: food"):
            self.assertIn(part, text)

    def test_results_from_the_same_second_are_both_kept(self):
        r = self.run_web([], {})
        with tempfile.TemporaryDirectory() as d:
            files = [web.save({**r, "question": str(n)}, Path(d)) for n in range(3)]
            self.assertEqual([json.loads(f.read_text(encoding="utf-8"))["question"] for f in files], ["0", "1", "2"])

    def test_search_is_tried_again_only_after_a_timeout_or_server_error(self):
        def http(code):
            return urllib.error.HTTPError("u", code, "no", {}, io.BytesIO(b"why"))
        good = io.BytesIO(b'{"results": [1]}')
        for first, calls in ((TimeoutError(), 2), (urllib.error.URLError(TimeoutError()), 2), (http(503), 2),
                             (http(429), 1), (http(401), 1), (urllib.error.URLError("no such host"), 1)):
            good.seek(0)
            answer = mock.MagicMock(**{"__enter__.return_value": good})
            with mock.patch.object(web.urllib.request, "urlopen", side_effect=[first, answer]) as opened, \
                    mock.patch.object(web.time, "sleep"):
                if calls == 2:
                    self.assertEqual(web.search("q"), [1])
                else:
                    self.assertRaises(web.SearchFailed, web.search, "q")
            self.assertEqual(opened.call_count, calls, first)
        with mock.patch.object(web.urllib.request, "urlopen", side_effect=[http(500), http(502)]), mock.patch.object(web.time, "sleep"):
            self.assertRaises(web.SearchFailed, web.search, "q")

    def test_one_failed_search_is_reported_and_the_other_is_used(self):
        def find(bad, refused=False):
            def run(q):
                asked.append(q)
                if q in bad:
                    raise web.SearchFailed("too slow", refused)
                return [page("https://tax.gov.ae", FIVE[1])]
            return run
        for bad in (["one"], ["two"]):
            asked = []
            self.assertEqual(web.search_all(["one", "two"], find(bad))[1], [{"query": bad[0], "error": "too slow"}])
            self.assertEqual(asked, ["one", "two"])
        for bad, refused, expected in ((["one", "two"], False, ["one", "two"]), (["one"], True, ["one"])):
            asked = []
            with self.assertRaises(SystemExit):
                web.search_all(["one", "two"], find(bad, refused))
            self.assertEqual(asked, expected)  # no second request after a refusal
        r = self.run_web([page("https://tax.gov.ae", FIVE[1])], {FIVE[1]: FIVE})
        r["failed_searches"] = [{"query": "one", "error": "too slow"}]
        self.assertIn("One search failed, so this rests on the other: one (too slow)", web.report(r))

    def test_weaker_answer_is_labelled_in_the_report(self):
        r = self.run_web([page("https://f.com", TEN[1]), page("https://tax.gov.ae", FIVE[1])], {FIVE[1]: FIVE, TEN[1]: TEN},
                         [{"answer": "10%", "sources": [2]}, {"answer": "5%", "sources": [1]}], kind="forum")
        text = web.report(r)
        self.assertEqual(r["verdict"], "SUPPORTED")
        self.assertLess(text.index("\n5%"), text.index("Weaker source says: 10%"))

    def test_pdf_source_shows_the_page_of_its_quote(self):
        url = "https://a.com/x"
        for text, number in (("Cover" + FILLER + "\f" + FIVE[1] + FILLER, 2), ("The standard VAT\frate is 5 percent" + FILLER, 1),
                             (FIVE[1] + FILLER, None)):
            r = self.run_web([page(url, "")], {FIVE[1]: FIVE}, live={url: text})
            self.assertEqual(r["sources"][0]["page"], number)
            self.assertEqual(f"page {number}" in web.report(r), number is not None)

    def test_saved_copy_is_not_used_when_the_site_refused(self):
        url = "https://a.com/x"
        self.assertEqual(self.run_web([page(url, FIVE[1])], {FIVE[1]: FIVE}, live={url: None})["verdict"], "NOT FOUND")
        self.assertEqual(self.run_web([page(url, FIVE[1])], {FIVE[1]: FIVE}, live={url: "Please log in"})["verdict"], "NOT FOUND")
        self.assertEqual(self.run_web([page(url, FIVE[1])], {FIVE[1]: FIVE}, live={url: ""})["verdict"], "UNCONFIRMED")


class Site(BaseHTTPRequestHandler):
    """A small site on this computer that stands in for every *.test host. `pages` maps host + path to a reply."""
    pages, seen = {}, []

    def do_GET(self):
        self.seen.append((self.headers["Host"] + self.path, dict(self.headers)))
        status, headers, body = self.pages.get(self.headers["Host"] + self.path, (404, {}, ""))
        self.send_response(status)
        for name, value in ({"Content-Type": "text/html"} | headers).items():
            self.send_header(name, value)
        self.end_headers()
        try:
            for part in [body] if isinstance(body, (str, bytes)) else body:
                self.wfile.write(part if isinstance(part, bytes) else part.encode())
        except OSError:
            pass  # the reader hung up, as it should on a slow page

    def log_message(self, *args):
        pass


class Reader(unittest.TestCase):
    def setUp(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        Site.pages, Site.seen = {}, []
        real = self.connect = web.connect

        def connect(host, port, until):
            if host.endswith(".test"):
                return socket.create_connection(server.server_address, timeout=max(0.1, until - time.monotonic()))
            return real(host, port, until)
        patch = mock.patch.object(web, "connect", connect)
        patch.start()
        self.addCleanup(patch.stop)

    def visited(self):
        return [url for url, _ in Site.seen]

    def test_only_public_addresses(self):
        for a in ("127.0.0.1", "10.0.0.1", "192.168.1.1", "169.254.169.254", "100.64.0.1", "0.0.0.0", "224.0.0.1", "239.1.1.1",
                  "240.0.0.1", "::1", "::", "fe80::1", "fc00::1", "fec0::1", "ff0e::1", "::ffff:127.0.0.1", "::ffff:8.8.8.8",
                  "2002:7f00:1::", "2001:0:1::", "64:ff9b::7f00:1"):
            self.assertFalse(web.public(a), a)
        for a in ("8.8.8.8", "2606:4700::1", "64:ff9b::808:808"):
            self.assertTrue(web.public(a), a)

    def test_only_ordinary_web_addresses(self):
        for url in ("file:///c:/x", "ftp://a.com/", "http://a.com:8080/", "https://a.com:80/", "https://me:pw@a.com/", "http://a.com:x/",
                    "http://127.0.0.1/", "http://[::1]/", "https:///x"):
            self.assertIsNone(web.fetch(url), url)
        self.assertEqual(web.split("https://a.com:443/x y?q=1"), ("https", "a.com", "/x%20y?q=1"))

    def test_connects_to_the_checked_address_and_one_bad_address_refuses_the_host(self):
        def lookup(*ips):
            return mock.patch.object(web.socket, "getaddrinfo", return_value=[(2, 1, 6, "", (ip, 443)) for ip in ips])
        with mock.patch.object(web.socket, "create_connection") as made:
            with lookup("8.8.8.8", "10.0.0.1"), self.assertRaises(web.Refused):
                self.connect("a.com", 443, time.monotonic() + 5)
            made.assert_not_called()
            with lookup("8.8.8.8") as looked:
                self.connect("a.com", 443, time.monotonic() + 5)
            self.assertEqual((made.call_args[0][0], looked.call_count), (("8.8.8.8", 443), 1))

    def test_redirects_are_checked_at_every_step(self):
        ok = (200, {}, "<p>Hello</p>")
        Site.pages = {"a.test/ok": (302, {"Location": "http://b.test/page"}, ""), "b.test/page": ok,
                      "a.test/inside": (302, {"Location": "http://127.0.0.1/"}, ""),
                      "a.test/file": (302, {"Location": "file:///c:/x"}, ""),
                      "a.test/closed": (302, {"Location": "http://c.test/private"}, ""), "c.test/private": ok,
                      "c.test/robots.txt": (200, {}, "User-agent: *\nDisallow: /private"),
                      "a.test/loop": (302, {"Location": "/loop"}, "")}
        self.assertEqual(web.fetch("http://a.test/ok"), "Hello")
        for path in ("inside", "file", "closed"):
            self.assertIsNone(web.fetch(f"http://a.test/{path}"), path)
        self.assertNotIn("c.test/private", self.visited())
        self.assertEqual(web.fetch("http://a.test/loop"), "")
        self.assertEqual(self.visited().count("a.test/loop"), web.MAX_REDIRECTS + 1)

    def test_a_refusal_is_not_a_technical_failure(self):
        for status, result in {401: None, 403: None, 429: None, 404: None, 500: "", 503: ""}.items():
            Site.pages = {"a.test/x": (status, {}, "no")}
            self.assertEqual(web.fetch("http://a.test/x"), result, status)
            Site.pages = {"a.test/robots.txt": (status, {}, "no"), "a.test/x": (200, {}, "Hello")}
            Site.seen.clear()
            self.assertEqual(web.fetch("http://a.test/x"), "Hello" if status == 404 else result, status)
            self.assertEqual("a.test/x" in self.visited(), status == 404)
        for error in (ssl.SSLCertVerificationError("bad"), TimeoutError(), socket.gaierror()):
            with mock.patch.object(web, "connect", side_effect=error):
                self.assertEqual(web.fetch("https://a.com/"), "")

    def test_only_html_and_plain_text(self):
        for kind, result in {"text/html; charset=utf-8": "Hi", "text/plain": "<b>Hi</b>", "application/pdf": None, "image/png": None}.items():
            Site.pages = {"a.test/x": (200, {"Content-Type": kind}, "<b>Hi</b>")}
            self.assertEqual(web.fetch("http://a.test/x"), result, kind)

    def serve_pdf(self, body):
        Site.pages = {"a.test/x.pdf": (200, {"Content-Type": "application/pdf"}, body)}
        return web.fetch("http://a.test/x.pdf")

    def test_pdf_is_skipped_without_the_library(self):
        with mock.patch.object(web.importlib.util, "find_spec", return_value=None):
            self.assertIsNone(self.serve_pdf(pdf("Hello")))

    def test_pdf_reader_is_killed_at_the_time_limit_and_gets_no_keys(self):
        here = mock.Mock(origin=__file__)
        with mock.patch.object(web.importlib.util, "find_spec", return_value=here), \
                mock.patch.dict("os.environ", {"GEMINI_API_KEY": "secret"}):
            with mock.patch.object(web, "PDF_READER", "import json, os; print(json.dumps([' '.join(os.environ).upper()]))"):
                self.assertNotIn("GEMINI", self.serve_pdf(b"%PDF"))
            start = time.monotonic()
            with mock.patch.object(web, "PDF_SECONDS", 1), mock.patch.object(web, "PDF_READER", "while True: pass"):
                self.assertIsNone(self.serve_pdf(b"%PDF"))
            self.assertLess(time.monotonic() - start, 5)

    def test_too_large_pdf_is_never_parsed(self):
        with mock.patch.object(web, "MAX_PDF_BYTES", 1000), mock.patch.object(web.subprocess, "run") as run:
            self.assertIsNone(self.serve_pdf(b"%PDF" + b"x" * 5000))
        run.assert_not_called()

    @needs_pypdf
    def test_pdf_text_keeps_its_pages(self):
        self.assertEqual([p.strip() for p in self.serve_pdf(pdf("One", "Two", "Three")).split("\f")], ["One", "Two", "Three"])
        with mock.patch.object(web, "MAX_PDF_PAGES", 2):
            self.assertNotIn("Three", self.serve_pdf(pdf("One", "Two", "Three")))

    @needs_pypdf
    def test_broken_locked_or_scanned_pdf_is_skipped(self):
        locked = b"/Encrypt << /Filter /Standard /V 1 /R 2 /P -4 /O <%s> /U <%s> >> /ID [<00> <00>]" % (b"00" * 32, b"00" * 32)
        for name, body in {"broken": b"%PDF-1.4 rubbish", "cut off": pdf("Hello")[:200], "empty": b"",
                           "scanned": pdf("", ""), "locked": pdf("Hello", extra=locked)}.items():
            self.assertIsNone(self.serve_pdf(body), name)

    def test_size_and_total_time_are_limited(self):
        Site.pages = {"a.test/big": (200, {"Content-Type": "text/plain"}, "x" * 5000)}
        with mock.patch.object(web, "MAX_BYTES", 1000):
            self.assertEqual(len(web.fetch("http://a.test/big")), 1000)

        def drip():
            for _ in range(60):
                time.sleep(0.1)
                yield "x"
        Site.pages = {"a.test/slow": (200, {}, drip())}
        start = time.monotonic()
        with mock.patch.object(web, "TIMEOUT", 1):
            self.assertEqual(web.fetch("http://a.test/slow"), "")
        self.assertLess(time.monotonic() - start, 3)

    def test_nothing_personal_is_sent(self):
        Site.pages = {"a.test/x": (302, {"Location": "/y", "Set-Cookie": "id=1"}, ""), "a.test/y": (200, {}, "Hello")}
        with mock.patch.dict("os.environ", {"TAVILY_API_KEY": "secret", "HTTP_PROXY": "http://127.0.0.1:9"}):
            self.assertEqual(web.fetch("http://a.test/x"), "Hello")
        for _, headers in Site.seen:
            self.assertEqual(set(headers), {"Host", "Accept-Encoding", "User-Agent", "Accept", "Connection"})
            self.assertEqual(headers["User-Agent"], "web-reader/0.1")

    def test_certificates_are_checked(self):
        context = ssl.create_default_context
        with mock.patch.object(web.ssl, "create_default_context", side_effect=context) as made:
            self.assertEqual(web.fetch("https://a.test/"), "")  # the stand-in site has no certificate
        self.assertEqual((context().verify_mode, context().check_hostname), (ssl.CERT_REQUIRED, True))
        made.assert_called_with()

    def test_robots_rules(self):
        everyone = "User-agent: *\n"
        for rules, path, answer in (
                (everyone + "Disallow: /", "/x", False), (everyone + "Disallow:", "/x", True), ("", "/x", True),
                (everyone + "Disallow: /*.pdf$", "/a.pdf", False), (everyone + "Disallow: /*.pdf$", "/a.pdf?x", True),
                (everyone + "Disallow: /*?s=", "/x?s=1", False), (everyone + "Disallow: /x$", "/xy", True),
                (everyone + "Allow: /\nDisallow: /private", "/private/x", False),
                (everyone + "Disallow: /a\nAllow: /a/b", "/a/b", True),
                ("User-agent: other\nDisallow: /", "/x", True),
                ("User-agent: other\nUser-agent: Web-Reader\nDisallow: /\n\n" + everyone + "Allow: /", "/x", False),
                ("\ufeff" + everyone + "# note\nCrawl-delay: 5\nDisallow: /x # why", "/x", False)):
            self.assertEqual(web.permits(rules, path), answer, (rules, path))


if __name__ == "__main__":
    unittest.main()
