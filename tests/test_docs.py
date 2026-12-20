"""Keeps the documentation honest: no broken local links, no files missing from the index."""
import re
import subprocess
import unittest
from urllib.parse import unquote

from negativespace.engine import ROOT

SKIP = ("runs/", "tests/", "negativespace/", "data/regulatory_corpus/", ".github/")


def files():
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [f for f in out.split("\0") if f and (ROOT / f).exists()]


class Docs(unittest.TestCase):
    def test_local_links_work(self):
        broken = []
        for f in files():
            if f.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+)\)", (ROOT / f).read_text(encoding="utf-8")):
                    path = unquote(link.split("#")[0])
                    if path and not re.match(r"\w+:", path) and not (ROOT / f).parent.joinpath(path).exists():
                        broken.append(f"{f} -> {link}")
        self.assertEqual(broken, [])

    def test_index_lists_every_document(self):
        index = (ROOT / "FOLDER_INDEX.md").read_text(encoding="utf-8")
        missing = [f for f in files() if not f.startswith(SKIP) and f"]({f})" not in index
                   and f not in ("FOLDER_INDEX.md", ".gitignore")]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
