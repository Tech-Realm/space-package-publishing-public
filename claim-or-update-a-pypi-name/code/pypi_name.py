#!/usr/bin/env python3
"""Claim a PyPI name or plan the next release of one you own.

usage:
  pypi_name.py normalize NAME            PEP 503 normalized form (what PyPI compares)
  pypi_name.py valid NAME                PEP 508 name syntax check
  pypi_name.py status NAME [--test]      taken (latest, releases) | available on pypi.org (or test.pypi.org)
  pypi_name.py plan NAME VERSION [--test] ok to upload VERSION? (refuses existing or not-newer versions)
  pypi_name.py bump VERSION patch|minor|major
  pypi_name.py selftest FIXTURE.json     offline cases for normalize/valid/bump/compare
Read-only: talks only to the public JSON API (https://docs.pypi.org/api/json/). The claim itself is the first upload
(publish-python-package-to-pypi) or a pending trusted publisher; nothing here writes to PyPI.
"""
import json
import re
import sys
import urllib.error
import urllib.request

NAME_RE = re.compile(r"^([A-Z0-9]|[A-Z0-9][A-Z0-9._-]*[A-Z0-9])$", re.I)


def normalize(n):
    return re.sub(r"[-_.]+", "-", n).lower()


def vkey(v):
    """Release-version sort key: 1.0.10 > 1.0.9; pre-releases (a/b/rc) sort before the final."""
    m = re.match(r"^(\d+(?:\.\d+)*)(?:(a|b|rc)(\d+))?(?:\.post(\d+))?(?:\.dev(\d+))?$", v)
    if not m:
        raise ValueError("not a plain PEP 440 version: %s" % v)
    nums = [int(x) for x in m.group(1).split(".")]
    while len(nums) < 4:
        nums.append(0)
    pre = {"a": 0, "b": 1, "rc": 2}.get(m.group(2), 3)
    return (nums, pre, int(m.group(3) or 0), int(m.group(4) or 0), -1 if m.group(5) else 0)


def bump(v, part):
    nums = [int(x) for x in re.match(r"^(\d+(?:\.\d+)*)", v).group(1).split(".")] + [0, 0]
    major, minor, patch = nums[:3]
    if part == "major":
        return "%d.0.0" % (major + 1)
    if part == "minor":
        return "%d.%d.0" % (major, minor + 1)
    return "%d.%d.%d" % (major, minor, patch + 1)


def fetch(name, test=False):
    host = "https://test.pypi.org" if test else "https://pypi.org"
    req = urllib.request.Request("%s/pypi/%s/json" % (host, normalize(name)), headers={"User-Agent": "lp-pack-check/1.0"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=20))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def main(a):
    cmd = a[0]
    test = "--test" in a
    idx = "test.pypi.org" if test else "pypi.org"
    if cmd == "normalize":
        print(normalize(a[1]))
    elif cmd == "valid":
        ok = bool(NAME_RE.match(a[1]))
        print("valid" if ok else "invalid: letters, digits, . _ - only; must start and end with a letter or digit")
        return 0 if ok else 1
    elif cmd == "status":
        if not NAME_RE.match(a[1]):
            print("invalid name")
            return 1
        d = fetch(a[1], test)
        if d is None:
            print("available %s on %s (no project; PyPI can still refuse names too similar to an existing project "
                  "or prohibited; the first upload or a pending trusted publisher is the claim)" % (normalize(a[1]), idx))
        else:
            rel = [v for v, files in d["releases"].items() if files]
            print("taken %s latest=%s releases=%d on %s" % (normalize(d["info"]["name"]), d["info"]["version"], len(rel), idx))
    elif cmd == "plan":
        name, ver = a[1], a[2]
        vkey(ver)
        d = fetch(name, test)
        if d is None:
            print("ok: %s %s would be the first release (claims the name on %s)" % (normalize(name), ver, idx))
            return 0
        allv = list(d["releases"])  # includes versions whose files were deleted: still unusable
        if ver in allv:
            print("refuse: %s %s already exists on %s (versions are immutable, even deleted ones); next patch is %s"
                  % (normalize(name), ver, idx, bump(max(allv, key=vkey), "patch")))
            return 2
        newest = max(allv, key=vkey) if allv else None
        if newest and vkey(ver) < vkey(newest):
            print("refuse: %s is older than the latest %s; installers would keep picking %s" % (ver, newest, newest))
            return 2
        print("ok: %s %s is new and newer than %s on %s" % (normalize(name), ver, newest, idx))
    elif cmd == "bump":
        print(bump(a[1], a[2]))
    elif cmd == "selftest":
        cases = json.load(open(a[1]))
        bad = []
        for c in cases["normalize"]:
            if normalize(c[0]) != c[1]:
                bad.append("normalize %s -> %s (want %s)" % (c[0], normalize(c[0]), c[1]))
        for n, want in cases["valid"]:
            if bool(NAME_RE.match(n)) != want:
                bad.append("valid %s" % n)
        for v, part, want in cases["bump"]:
            if bump(v, part) != want:
                bad.append("bump %s %s" % (v, part))
        for lo, hi in cases["order"]:
            if not vkey(lo) < vkey(hi):
                bad.append("order %s < %s" % (lo, hi))
        n = sum(len(cases[k]) for k in ("normalize", "valid", "bump", "order"))
        if bad:
            print("selftest FAILED: " + "; ".join(bad))
            return 1
        print("selftest ok: %d cases" % n)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
