# Blood Imprint — the spell

**Status:** Cast

## Purpose

The spell compares HookHash values against expected values and reports where they match and where they differ. Imprint consumes Blood Hookscan's output shape as its input: it runs over Hookscan's rendered lines, not over the ledger. The read belongs to Hookscan; the comparison belongs to Imprint; neither spell re-implements the other's half. The oracle is the HookHash recorded in each install log — S3's in hookcraft log 0004, S4's in log 0005 — and, for the four built Hooks whose logs name install transactions rather than hashes, the expectation recorded from the validated ledger through Hookscan at capture time, stated in the open in the fixtures file.

## The law of this spell

Imprint never signs. Imprint never submits. The spell holds no keys and makes no network request. Its whole input is two files: Hookscan's output and an expectations file.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** this spell's own Fs reads of the two named input files and Stdio. Nothing else is declared; the package carries no dependencies.
- **Enforced restriction:** each input file is refused above 1,048,576 bytes (the house ceiling); a malformed expectation line names its line number and exits 2; a malformed Hookscan line (a `HOOKSCAN` line without a parseable account and hash) refuses the whole run as `bad_scan` — Imprint never renders a verdict over input it could not parse whole.
- **Stated plainly:** the spell reads only the two files named in its arguments. That is a discipline of this spell's code, stated in the open.

## Protocol

Usage: `blood_imprint check <hookscan-output> <expectations>`.

The expectations file holds one judgement per line: `expect <account> <HOOKHASH>` or `expect-absent <account>`. Blank lines and `#` commentary are allowed.

```
IMPRINT account=<a> verdict=MATCH hookhash=<H>
IMPRINT account=<a> verdict=MATCH state=absent
IMPRINT account=<a> verdict=DIFFER expected=<E> found=<F>
IMPRINT account=<a> verdict=DIFFER expected=<E> found=absent
IMPRINT account=<a> verdict=DIFFER expected=absent found=<F>
IMPRINT account=<a> verdict=UNEXPECTED hookhash=<H>
IMPRINT_TOTAL match=<n> differ=<n>
```

Exit 0 when differ is 0; exit 1 when any verdict differs or stands unexpected; exit 2 on a malformed input (`IMPRINT_ERROR line=<n>`, `IMPRINT_ERROR error=bad_scan`, `IMPRINT_ERROR error=too_large`) or usage.

## The comparison

- Hash comparison is exact and case-sensitive over the 64 uppercase hex characters. One byte changed in an expectation is a DIFFER, never a match.
- A hook found in the scan with no expectation renders UNEXPECTED and counts as a differ: silence about an installed Hook is not a pass.
- A DIFFER is a first-class verdict, not a spell error. The differ path is what makes the match evidence mean anything, and the evidence below proves both directions: an expectation altered by one byte differs; an expectation against a hookless account differs with `found=absent`; an `expect-absent` against a hooked account differs with `expected=absent`.

## Limits

One comparison per run; two input files, each bounded at 1,048,576 bytes. No network requests.

## Proof tier

**Composition tier: the spell's input is Hookscan's output, and the live proof runs over live Hookscan output.** Receipts: `blood check` ok, `blood lint` 0 findings, `blood test` 6/6; `imprint.py check` AGREE on all 7 cases — the six-account fixture match, the altered-byte differ, the hookless differ, the expect-absent differ, two refusals, and the live proof: fresh `account_objects` reads of the six court accounts (S3, S4, Ribcage, Pulse, Transfusion, Bloodbank) rendered by the cast Hookscan binary and judged MATCH, 6 of 6, against the logged expectations.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
