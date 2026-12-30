# postfiatd AMM mathematics — model and evidence

Exact-arithmetic model of AMM mathematics in postfiatd at pinned
commit `0085a1ff885d6a446369cf73a4430f75af22be55`: constant-product
invariant, swap spot price/impact/rounding, LP issuance and
redemption, trading fee and auction-slot discount, empty/one-sided
pool guards. Model only; does not execute postfiatd.

Contents: `REPORT.md`, `INDEX.md`, `harness.py`, `logs/` (unedited
harness, clean-copy, pin, tamper transcripts), `MANIFEST.sha256`,
`verify_upstream.sh`, `ci-evidence.md`, `.github/workflows/`.

Run:

```sh
python3 harness.py
sha256sum -c MANIFEST.sha256
bash verify_upstream.sh
```
