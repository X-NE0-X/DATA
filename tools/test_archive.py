from copy import deepcopy
from hashlib import md5
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from package import prepare, check_zip
from zenodo import API, ORIGIN, run
from link import update


class LocalAPI:
    """In-memory transport. It has no publication or deletion routes."""
    def __init__(self):
        self.db = {}
        self.uploads = 0

    def __call__(self, method, url, data=None):
        return deepcopy(self.handle(method, url, data))

    def add(self, meta):
        n = len(self.db) + 1
        self.db[n] = dict(id=n, conceptrecid=str(n), metadata=meta, submitted=False,
                          state="unsubmitted", files=[], links={"bucket": f"{ORIGIN}/api/files/{n}"})
        return self.db[n]

    def handle(self, method, url, data):
        if method == "GET" and url.startswith(API + "?"):
            return list(self.db.values())
        if method == "POST" and url == API:
            return self.add(data["metadata"])
        if method == "POST" and url.endswith("/actions/newversion"):
            old = self.db[int(url.split("/")[-3])]
            new = self.add(deepcopy(old["metadata"]))
            new.update(files=deepcopy(old["files"]), conceptrecid=old["conceptrecid"])
            return {"links": {"latest_draft": f"{API}/{new['id']}"}}
        if method == "PUT" and url.startswith(ORIGIN + "/api/files/"):
            ident, name = url.split("/")[-2:]
            d = self.db[int(ident)]
            assert not d["submitted"]
            self.uploads += 1
            d["files"] = [dict(filename=name, filesize=len(data),
                               checksum=md5(data, usedforsecurity=False).hexdigest())]
            return {}
        if url.startswith(API + "/"):
            d = self.db[int(url.split("/")[-1])]
            if method == "GET":
                return d
            if method == "PUT" and not d["submitted"]:
                d.update(data)
                return d
        raise AssertionError((method, url))


class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.api = LocalAPI()
        self.a = self.make("First")

    def make(self, name, version="1.0.0"):
        folder = self.root / name
        (folder / "files").mkdir(parents=True, exist_ok=True)
        (folder / "files" / "value").write_bytes((name + version).encode())
        meta = dict(title=name, description="Test", keywords=["example"], creators=[{"name": "A, B"}],
                    version=version, files=2, archive=f"{name}_Replication.zip")
        (folder / "paper.json").write_text(json.dumps(meta), encoding="utf-8")
        return prepare(name, self.root)

    def test_isolated_and_repeatable(self):
        b = self.make("Second")
        self.assertEqual(self.a.sha, prepare("First", self.root).sha)
        with ZipFile(self.a.path) as z:
            self.assertEqual(z.read("value"), b"First1.0.0")
        for p in (self.a, b, self.a):
            run(p, "draft", self.api)
        self.assertEqual((len(self.api.db), self.api.uploads), (2, 2))

    def test_fail_closed(self):
        for name in ("../First", "First/files", "first;echo", ".", ""):
            with self.assertRaises(ValueError):
                prepare(name, self.root)
        with self.assertRaises(ValueError):
            run(self.a, "publish", self.api)
        with ZipFile(self.a.path, "a") as z:
            z.writestr("../escape", "unsafe")
        with self.assertRaises(ValueError):
            check_zip(self.a.path, 3)

    def test_mismatch_and_private_doi(self):
        run(self.a, "draft", self.api)
        with self.assertRaises(ValueError):
            run(self.a, "sync-doi", self.api)
        self.api.db[1]["files"][0]["checksum"] = "different"
        with self.assertRaises(ValueError):
            run(self.a, "draft", self.api)
        self.assertEqual(self.api.uploads, 1)

    def test_recover_empty_draft_and_reject_wrong_host(self):
        run(self.a, "draft", self.api)
        d = self.api.db[1]
        d["files"] = []
        run(self.a, "draft", self.api)
        self.assertEqual(len(self.api.db), 1)
        d["files"] = []
        d["links"]["bucket"] = "https://other.invalid/api/files/1"
        with self.assertRaises(ValueError):
            run(self.a, "draft", self.api)

    def test_published_version_immutable(self):
        run(self.a, "draft", self.api)
        self.api.db[1].update(submitted=True, state="done", doi="10.5281/zenodo.12345")
        original = deepcopy(self.api.db[1])
        doi = run(self.a, "sync-doi", self.api)
        self.assertEqual(doi, original["doi"])
        with self.assertRaises(ValueError):
            run(self.a, "draft", self.api)
        new = self.make("First", "1.1.0")
        run(new, "draft", self.api)
        run(new, "draft", self.api)
        self.assertEqual(self.api.db[1], original)
        self.assertEqual(self.api.db[2]["conceptrecid"], original["conceptrecid"])
        self.assertEqual(self.api.db[2]["metadata"]["version"], "1.1.0")
        row = "| Title | Authors | 1.0.0 | File | Pending | <!-- doi:First -->\n"
        result = update(row, "First", doi)
        self.assertIn("https://doi.org/" + doi, result)
        self.assertEqual(result, update(result, "First", doi))
