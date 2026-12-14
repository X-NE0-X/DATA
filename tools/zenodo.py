"""Create private Zenodo drafts for one paper or read a published DOI."""
from html import escape
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from package import prepare, require

ORIGIN = "https://zenodo.org"
API = ORIGIN + "/api/deposit/depositions"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(method, url, data=None):
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.netloc == "zenodo.org"
            and parts.path.startswith("/api/") and not parts.fragment, "Unexpected API host")
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    require(token, "Set the ZENODO_TOKEN Actions secret with deposit:write on zenodo.org")
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json",
               "User-Agent": "PaperReplication/1.0 (+https://github.com/X-NE0-X/DATA)"}
    if isinstance(data, bytes):
        headers["Content-Type"] = "application/octet-stream"
    elif data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    req = Request(url, data, headers, method=method)
    try:
        with build_opener(NoRedirect).open(req, timeout=180) as response:
            return json.load(response)
    except HTTPError as err:
        # Server messages can contain private metadata. Report only field names.
        try:
            fields = [x.get("field", "") for x in json.loads(err.read()).get("errors", [])]
            fields = [f for f in fields if re.fullmatch(r"[a-zA-Z0-9._-]+", f)]
        except (ValueError, AttributeError, TypeError):
            fields = []
        hint = " Check token host and scopes." if err.code in (401, 403) else ""
        raise RuntimeError(f"Zenodo {method} returned HTTP {err.code}. Fields: {fields}.{hint}") from None


def metadata(pkg):
    meta = pkg.meta
    return {
        "title": "Replication data and code for " + meta["title"],
        "description": "<p>" + escape(meta["description"]) + "</p>",
        "creators": meta["creators"], "upload_type": "dataset",
        "version": meta["version"],
        "keywords": [*meta["keywords"], "X-NE0-X-DATA-" + pkg.paper],
        "notes": f"Source: https://github.com/X-NE0-X/DATA/tree/main/{pkg.paper}\nSHA-256: {pkg.sha}",
        # The authors choose public access terms and licensing in Zenodo.
        "access_right": "closed",
    }


def owned_records(meta, call):
    matches = []
    marker = meta["keywords"][-1]
    for page in range(1, 101):
        records = call("GET", f"{API}?all_versions=true&size=100&page={page}")
        require(isinstance(records, list), "Unexpected deposition list")
        for record in records:
            remote = record.get("metadata", {})
            if marker in (remote.get("keywords") or []):
                matches.append(record)
            elif remote.get("title") == meta["title"]:
                raise ValueError("Matching title with no paper identifier. Check Zenodo before creating a duplicate.")
        if len(records) < 100:
            return matches
    raise ValueError("Incomplete deposition search. No change made.")


def is_draft(record):
    return record.get("submitted") is False and record.get("state") in ("unsubmitted", "draft")


def record_url(record):
    return f"{API}/{int(record['id'])}"


def matches_file(item, pkg):
    return (item.get("filename", item.get("key")) == pkg.path.name
            and item.get("checksum", "").removeprefix("md5:") == pkg.md5
            and int(item.get("filesize", item.get("size", -1))) == pkg.path.stat().st_size)


def check_files(record, pkg):
    files = record.get("files") or []
    require(len(files) == 1 and matches_file(files[0], pkg), "Zenodo file size or checksum differs")


def version(record):
    return record["metadata"].get("version")


def create_revision(parent, call):
    result = call("POST", record_url(parent) + "/actions/newversion")
    link = result["links"]["latest_draft"]
    require(re.fullmatch(re.escape(API) + r"/[0-9]+", link), "Invalid new-version URL")
    new = call("GET", link)
    require(is_draft(new) and new["id"] != parent["id"]
            and new.get("conceptrecid") == parent.get("conceptrecid"), "Unexpected version family")
    return new


def read_doi(record, pkg):
    require(record.get("submitted") and record.get("state") == "done", "Record not published")
    check_files(record, pkg)
    doi = record.get("doi") or record["metadata"].get("doi", "")
    require(re.fullmatch(r"10\.5281/zenodo\.[0-9]+", doi), "Expected a published Zenodo version DOI")
    return doi


def run(pkg, mode, call=request):
    require(mode in ("draft", "sync-doi"), "Unknown action")
    meta = metadata(pkg)
    records = owned_records(meta, call)
    public = [r for r in records if r.get("submitted") and r.get("state") == "done"]
    drafts = [r for r in records if is_draft(r)]
    require(len(records) == len(public) + len(drafts) and len(drafts) <= 1,
            "Ambiguous record state. Check the Zenodo dashboard.")
    require(len({str(r.get("conceptrecid")) for r in public}) <= 1, "Multiple record families")
    same = [r for r in public if version(r) == meta["version"]]
    require(len(same) <= 1, "Duplicate published version")
    if mode == "sync-doi":
        require(len(same) == 1, "No published record for this version. Draft DOIs stay private.")
        return read_doi(same[0], pkg)
    require(not same, "This version is already published. Use sync-doi or prepare a new version.")
    parent = max(public, key=lambda r: int(r["id"]), default=None)
    if drafts:
        draft = call("GET", record_url(drafts[0]))
        require(is_draft(draft) and meta["keywords"][-1] in draft["metadata"].get("keywords", []),
                "Draft changed. Review it on Zenodo.")
    elif parent:
        draft = create_revision(parent, call)
    else:
        draft = call("POST", API, {"metadata": meta})
    require(is_draft(draft), "Expected a private, unsubmitted Zenodo draft")
    url = record_url(draft)
    inherited = False
    if parent:
        require(draft.get("conceptrecid") and draft["conceptrecid"] == parent.get("conceptrecid"),
                "Draft belongs to another record family")
        inherited = version(draft) == version(parent)
    require(version(draft) in (None, "", meta["version"]) or inherited,
            "Another version is being edited. Review it before uploading.")
    files = draft.get("files") or []
    require(len(files) <= 1, "Draft has additional files. No files will be removed.")
    same_file = bool(files and matches_file(files[0], pkg))
    if files and not same_file:
        # Only replace an unmodified file inherited in a new draft, never a manual upload.
        original = (parent or {}).get("files") or []
        require(inherited and len(original) == 1 and files[0]["filename"] == pkg.path.name
                and original[0]["filename"] == pkg.path.name
                and files[0]["checksum"] == original[0]["checksum"],
                "Draft contains a different file. Check the draft before retrying.")
    remote = draft.get("metadata", {})
    if inherited or not remote.get("title"):
        draft = call("PUT", url, {"metadata": meta})
        remote = draft["metadata"]
    require(is_draft(draft) and remote.get("version") == meta["version"]
            and remote.get("title") == meta["title"]
            and meta["keywords"][-1] in remote.get("keywords", []),
            "Draft metadata differs. Check the title, version and paper identifier.")
    if not same_file:
        bucket = draft["links"]["bucket"]
        require(re.fullmatch(re.escape(ORIGIN) + r"/api/files/[0-9A-Fa-f-]+", bucket),
                "Unexpected file bucket")
        call("PUT", bucket + "/" + quote(pkg.path.name), pkg.path.read_bytes())
    saved = call("GET", url)
    require(is_draft(saved) and version(saved) == meta["version"], "Draft state changed")
    check_files(saved, pkg)
    return None


if __name__ == "__main__":
    paper, mode = sys.argv[1:]
    doi = run(prepare(paper), mode)
    if mode == "draft":
        print("Verified private Zenodo draft. One ZIP, matching size and MD5. Nothing published.")
    if doi:
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as f:
            f.write(f"doi={doi}\n")
