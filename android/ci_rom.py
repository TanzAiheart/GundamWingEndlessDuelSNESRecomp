"""Fetch an original ROM from an explicitly configured private GitHub release."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile

SIZE = 2097152
HASH = "dd94308d822636c6ddf73c5e2644c84f2eb8fb4d9201150fc5f37d44d6f423f1"
LIMIT = 8 * 1024 * 1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def request(url, token, accept):
    return urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": accept,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "gwed-private-ci",
    })

def bounded(response):
    with response:
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("Private ROM asset exceeds size limit")
    return data

def normalize(data):
    if len(data) == SIZE + 512:
        data = data[512:]
    if len(data) != SIZE or hashlib.sha256(data).hexdigest() != HASH:
        raise ValueError("ROM identity mismatch")
    return data

def decode(data):
    if not zipfile.is_zipfile(io.BytesIO(data)):
        return normalize(data)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = [i for i in archive.infolist() if not i.is_dir() and
                   i.filename.lower().endswith((".sfc", ".smc"))]
        if len(members) != 1 or members[0].file_size not in (SIZE, SIZE + 512):
            raise ValueError("Expected exactly one matching ROM in ZIP")
        with archive.open(members[0]) as f:
            return normalize(f.read(SIZE + 513))

def main(dest):
    token, repo, asset = (os.environ[k] for k in
                          ("ROM_TOKEN", "ROM_REPO", "ROM_ASSET_ID"))
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or not asset.isdigit():
        raise ValueError("Invalid private release configuration")
    base = "https://api.github.com/repos/" + repo
    opener = urllib.request.build_opener(NoRedirect)
    with opener.open(request(base, token, "application/vnd.github+json"), timeout=60) as f:
        if not json.load(f).get("private"):
            raise ValueError("ROM repository must be private")
    try:
        response = opener.open(request(base + "/releases/assets/" + asset,
                                       token, "application/octet-stream"), timeout=60)
    except urllib.error.HTTPError as error:
        if error.code not in (301, 302, 303, 307, 308):
            raise
        location = error.headers.get("Location", "")
        url = urllib.parse.urlsplit(location)
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("Unexpected release download redirect")
        # Do not forward the GitHub authorization header to the signed URL.
        response = urllib.request.urlopen(location, timeout=120)
    data = decode(bounded(response))
    dest = Path(dest)
    dest.touch(mode=0o600, exist_ok=False)
    dest.write_bytes(data)
    print("Original ROM verified (size and SHA-256).")

if __name__ == "__main__":
    main(sys.argv[1])
