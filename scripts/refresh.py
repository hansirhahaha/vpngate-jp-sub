#!/usr/bin/env python3
"""Refresh vpngate-jp.yaml from the VPN Gate public server list.

Data source order:
1. Official list: https://www.vpngate.net/api/iphone/
2. Hourly mirror (sha256-verified against its latest.json manifest):
   https://github.com/GeorgeXie2333/vpngate-list-mirror

Only Japan volunteer nodes are kept: public-vpn relay rows (Tsukuba
University public relays, heavily flagged, not residential) are dropped
before scripts/build_clash.py ranks the pool by ip-api proxy/hosting
verdicts. On any failure this exits non-zero and leaves the previous
vpngate-jp.yaml untouched.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "vpngate-jp.yaml")
OFFICIAL = "https://www.vpngate.net/api/iphone/"
MIRROR_MANIFEST = ("https://raw.githubusercontent.com/"
                   "GeorgeXie2333/vpngate-list-mirror/main/latest.json")
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def official_csv():
    return fetch(OFFICIAL).decode("utf-8", errors="replace")


def mirror_csv():
    manifest = json.loads(fetch(MIRROR_MANIFEST).decode("utf-8"))
    commit = manifest["data_commit"]
    meta = manifest["files"]["data/vpngate.csv"]
    url = ("https://raw.githubusercontent.com/GeorgeXie2333/"
           "vpngate-list-mirror/%s/data/vpngate.csv" % commit)
    raw = fetch(url)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != meta["sha256"]:
        raise ValueError("mirror csv sha256 mismatch: %s != %s"
                         % (digest, meta["sha256"]))
    print("mirror snapshot fetched_at=%s commit=%s"
          % (manifest.get("fetched_at"), commit), file=sys.stderr)
    return raw.decode("utf-8", errors="replace")


def jp_volunteers(csv_text):
    lines = csv_text.splitlines()
    header = [l for l in lines[:2]]
    rows = [l for l in lines
            if ",Japan,JP," in l and not l.startswith("public-vpn")]
    if len(rows) < 5:
        raise ValueError("only %d JP volunteer rows, refusing" % len(rows))
    print("JP volunteer rows: %d" % len(rows), file=sys.stderr)
    return "\n".join(header + rows) + "\n"


def main():
    try:
        csv_text = official_csv()
        print("source: official vpngate.net", file=sys.stderr)
    except Exception as e:
        print("official fetch failed (%s), falling back to mirror" % e,
              file=sys.stderr)
        csv_text = mirror_csv()
    filtered = jp_volunteers(csv_text)
    with tempfile.NamedTemporaryFile("w", suffix=".csv",
                                     delete=False) as f:
        f.write(filtered)
        tmp_csv = f.name
    tmp_out = OUT + ".new"
    env = dict(os.environ, VPNGATE_IP_CHECK_BUDGET="60")
    try:
        subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "scripts", "build_clash.py"),
             "--country", "JP", "--top-n", "15", "--tcp-only",
             "--csv", tmp_csv, "--out", tmp_out],
            check=True, env=env)
        with open(tmp_out, encoding="utf-8") as f:
            content = f.read()
        if "type: openvpn" not in content:
            raise ValueError("generated yaml has no openvpn nodes")
        os.replace(tmp_out, OUT)
        print("wrote %s (%d bytes)" % (OUT, len(content)), file=sys.stderr)
    finally:
        for p in (tmp_csv, tmp_out):
            if os.path.exists(p):
                os.unlink(p)


if __name__ == "__main__":
    main()
