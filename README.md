# blood-imprint

<p align="center"><img src="assets/logo.png" width="280"></p>

**Status: ✅ CAST** — built and verified 2026-12-25 (Batch D.3).
**Stance:** Open — Local. **Capabilities:** this spell's own `Fs` reads of the two named input files and `Stdio`. No dependencies, no network.
**Writing:** the Ledger writing. Imprint speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

Compare HookHash values against expected values and report where they match and where they differ. Imprint consumes Blood Hookscan's output shape as its input — it composes over Hookscan's rendered lines and does not re-implement the ledger read. The oracle is the HookHash in each install log (S3 in hookcraft log 0004, S4 in log 0005; the four built Hooks' expectations stand recorded in `fixtures/expectations.txt` with their provenance). **The spell never signs. The spell never submits.**

## Protocol

```
$ blood_imprint check all-scans.txt fixtures/expectations.txt
IMPRINT account=r2zrdJX8rNxPUd6vBx9eMDZXL9AyfUHst verdict=MATCH hookhash=43814A5A4678D6CA5C427D19D9FD272E7B9261467E877595BB5C73F2491B583A
IMPRINT account=rEqGQnc41DGxMvKiNF6Quh9oWKjfBKQtps verdict=MATCH hookhash=0DEB58950D262747756051A6A7999FF236D5A4D176CF3AFDB34ADCD3C1BA58DA
...
IMPRINT_TOTAL match=6 differ=0
```

A DIFFER is a first-class verdict, not an error: an expectation altered by one byte differs, an expectation against a hookless account differs with `found=absent`, and the evidence proves both directions — the differ path is what makes the match evidence mean anything. The full verdict set stands in [SPELL.md](SPELL.md).

## Proof tier

**Composition tier.** The spell's input is Hookscan's output; the live proof runs over live Hookscan output — fresh node reads of the six court accounts rendered by the cast Hookscan binary, judged MATCH 6 of 6 against the logged expectations by the cross-check.

## Caller

`imprint.py` is the independent cross-check. It ports the comparison to Python, runs the Blood binary on the recorded Hookscan outputs (match, altered-byte, hookless, expect-absent, and refusal cases), then performs the live proof.

- `python3 imprint.py check` — every line must read AGREE

## Receipts (2026-12-25, cast 0.1.0)

- `blood check` ok · `blood lint` 0 findings · `blood test` **6/6**
- Binary: `blood_imprint`, 177,240 bytes, native ELF
- Cross-check: `imprint.py check` — **AGREE 7/7**: fixture match 6/6, altered-byte DIFFER, hookless DIFFER, expect-absent DIFFER, 2 refusals, and the live six-account MATCH proof

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
