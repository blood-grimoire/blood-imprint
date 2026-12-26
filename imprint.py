#!/usr/bin/env python3
"""Blood Imprint — the independent cross-check.

An independent Python implementation of the Imprint comparison.
It runs the Blood binary on the recorded Hookscan outputs and
compares verdict for verdict, then performs the live proof: it
reads the six court accounts live from https://xahau-test.net/,
renders them through the cast Blood Hookscan binary, and runs
both Imprint implementations over the live scan against the
logged expectations. The differ path is proven three ways: an
expectation altered by one byte, an expectation against a
hookless account, and an expect-absent against a hooked account.

Usage: python3 imprint.py check
Every case prints AGREE or DISAGREE; the run exits 0 only when
every case agrees.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "blood_imprint")
HOOKSCAN = os.path.join(HERE, "..", "blood-hookscan", "blood_hookscan")
FIX = os.path.join(HERE, "fixtures")
NODE = "https://xahau-test.net/"
ACCOUNTS = [
    "r2zrdJX8rNxPUd6vBx9eMDZXL9AyfUHst",
    "rEqGQnc41DGxMvKiNF6Quh9oWKjfBKQtps",
    "rLDg9iqtNWSMhZJEr89TWLKsesKP5bTNqj",
    "rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR",
    "rNJCXchxURSZVwwVgc3eJXoNn5GZsHmFAX",
    "rPieNRwRwQafVf6ctcrh4ByxskXU2NT17o",
]
results = []


def report(case, ok, detail=""):
    results.append(ok)
    print(f"{'AGREE' if ok else 'DISAGREE'} {case} {detail}".rstrip())


def parse_scan(text):
    found = []
    for line in text.splitlines():
        if line.startswith("HOOKSCAN account="):
            toks = dict(t.split("=", 1) for t in line.split(" ")[1:]
                        if "=" in t)
            found.append((toks["account"], toks["hookhash"]))
    return found


def parse_expectations(text):
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if parts[0] == "expect":
            out.append((parts[1], parts[2], False))
        else:
            out.append((parts[1], "", True))
    return out


def render_py(scan_text, exp_text):
    found = parse_scan(scan_text)
    expects = parse_expectations(exp_text)
    lines = []
    matched = differed = 0
    for account, h, absent in expects:
        hit = next((hh for a, hh in found if a == account), None)
        if absent:
            if hit is None:
                lines.append(f"IMPRINT account={account} verdict=MATCH state=absent")
                matched += 1
            else:
                lines.append(f"IMPRINT account={account} verdict=DIFFER expected=absent found={hit}")
                differed += 1
        elif hit is None:
            lines.append(f"IMPRINT account={account} verdict=DIFFER expected={h} found=absent")
            differed += 1
        elif hit == h:
            lines.append(f"IMPRINT account={account} verdict=MATCH hookhash={hit}")
            matched += 1
        else:
            lines.append(f"IMPRINT account={account} verdict=DIFFER expected={h} found={hit}")
            differed += 1
    for a, hh in found:
        if a not in [e[0] for e in expects]:
            lines.append(f"IMPRINT account={a} verdict=UNEXPECTED hookhash={hh}")
            differed += 1
    lines.append(f"IMPRINT_TOTAL match={matched} differ={differed}")
    return "\n".join(lines) + "\n", (0 if differed == 0 else 1)


def run_blood(scan_path, exp_path):
    p = subprocess.run([BIN, "check", scan_path, exp_path],
                       capture_output=True, text=True)
    return p.stdout, p.returncode


def rpc(method, params):
    body = json.dumps({"method": method, "params": [params]})
    p = subprocess.run(
        ["curl", "-s", "-A",
         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
         "-H", "Content-Type: application/json", "-d", body, NODE],
        capture_output=True, text=True, timeout=60)
    return p.stdout


def main():
    names = ["s3", "s4", "ribcage", "pulse", "transfusion", "bloodbank"]
    all_scan = "".join(open(os.path.join(FIX, f"scan-{n}.txt")).read()
                       for n in names)
    tmp_scan = "/tmp/imprint-all.txt"
    open(tmp_scan, "w").write(all_scan)
    exp = os.path.join(FIX, "expectations.txt")

    out, code = run_blood(tmp_scan, exp)
    want, wcode = render_py(all_scan, open(exp).read())
    report("fixture-all-match", out == want and code == wcode == 0)

    alt = os.path.join(FIX, "expectations-altered.txt")
    out, code = run_blood(tmp_scan, alt)
    want, wcode = render_py(all_scan, open(alt).read())
    report("fixture-altered-byte-differs",
           out == want and code == wcode == 1 and "verdict=DIFFER" in out)

    nohook = os.path.join(FIX, "scan-no-hook.txt")
    out, code = run_blood(nohook, exp)
    want, wcode = render_py(open(nohook).read(), open(exp).read())
    report("fixture-hookless-differs",
           out == want and code == wcode == 1 and "found=absent" in out)

    absent_exp = "/tmp/imprint-absent.txt"
    open(absent_exp, "w").write(
        "expect-absent rEqGQnc41DGxMvKiNF6Quh9oWKjfBKQtps\n")
    s4 = os.path.join(FIX, "scan-s4.txt")
    out, code = run_blood(s4, absent_exp)
    want, wcode = render_py(open(s4).read(), open(absent_exp).read())
    report("fixture-expect-absent-differs",
           out == want and code == wcode == 1 and "expected=absent" in out)

    bad_exp = "/tmp/imprint-bad.txt"
    open(bad_exp, "w").write("expect rA SHORT\n")
    p = subprocess.run([BIN, "check", s4, bad_exp],
                       capture_output=True, text=True)
    report("refusal-bad-expectation",
           p.returncode == 2 and p.stdout == "IMPRINT_ERROR line=1\n")
    p = subprocess.run([BIN], capture_output=True, text=True)
    report("refusal-usage",
           p.returncode == 2 and p.stdout == "IMPRINT_ERROR usage\n")

    # Live proof: fresh Hookscan output over the six accounts,
    # rendered by the cast Hookscan binary from live captures.
    live_scan = ""
    for acct in ACCOUNTS:
        raw = rpc("account_objects", {"account": acct,
                                      "ledger_index": "validated"})
        cap = "/tmp/imprint-live-cap.json"
        open(cap, "w").write(raw)
        p = subprocess.run([HOOKSCAN, "scan", cap],
                           capture_output=True, text=True)
        live_scan += p.stdout
    live_path = "/tmp/imprint-live-scan.txt"
    open(live_path, "w").write(live_scan)
    out, code = run_blood(live_path, exp)
    want, wcode = render_py(live_scan, open(exp).read())
    report("live-six-accounts-match",
           out == want and code == wcode == 0 and "differ=0" in out)

    print(f"imprint cross-check: {sum(results)}/{len(results)} AGREE")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
