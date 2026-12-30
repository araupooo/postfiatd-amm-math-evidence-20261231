# AMM mathematics in postfiatd — technical report

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`
(postfiatorg/postfiatd). Citations read in the GitHub blob view of
that pinned tree. `harness.py` is a behavioural model only; it does
not execute postfiatd.

## Source map

- `src/xrpld/app/misc/AMMHelpers.h` (pinned tree) — core AMM helper
  declarations: `ammLPTokens` (initial LP issuance), `adjustLPToken`
  with `Deposit`/`Withdraw` modes, `swapAssetIn` / `swapAssetOut`
  with the constant-product derivations documented inline:
  with reserves I (in) and O (out), fee factor
  `f = 1 - tfee/100000`, swap-in output
  `o = O - I*O/(I + i*f)` and swap-out required input
  `i = ((I*O)/(O - o) - I)/f`. The same header declares
  `ammAuctionTimeSlot` and `ammAuctionTimeSlotFee`
  (auction-slot discounted fee) and `ammLPTokenRate`.
- `src/xrpld/app/misc/AMMHelpers.cpp` — implementations of the above.
- `src/xrpld/app/tx/detail/AMMCreate.cpp`, `AMMDeposit.cpp`,
  `AMMWithdraw.cpp`, `AMMBid.cpp` — transaction-level application of
  pool creation, LP deposit/withdrawal, and auction-slot bidding.

## Claims modelled (exact Fraction arithmetic)

1. Fee factor: `f = 1 - tfee/100000`; tfee 0 gives f=1, tfee 300
   gives 997/1000, tfee 1000 (1%) gives 99/100.
2. Spot price is the reserve ratio O/I.
3. Swap-in exact values (e.g. 100 into a 1000x1000 pool, zero fee,
   yields exactly 1000/11); output is always below the out-reserve.
4. Constant-product invariant: preserved exactly at zero fee for
   multiple swap sizes; strictly grows when a fee is charged (fee
   retained in the pool).
5. Price impact: effective price falls monotonically with swap size
   and is below spot for any positive size.
6. Swap-out inverts swap-in exactly at fee levels 0, 300, 1000.
7. Auction-slot discount: a lower effective tfee yields strictly
   more output for the same input (modelled as reduced tfee).
8. LP issuance: initial LP tokens follow sqrt(amount1*amount2)
   (integer cases 100x400->200, 1000x1000->1000, 9x16->12);
   balanced deposits mint proportionally to pool share; redemption
   returns the same fraction of both reserves; balanced round-trip
   is exact; single-asset deposit growth is below balanced growth
   for the same added value.
9. Empty/one-sided pools and zero-amount swaps are guarded cases.
10. Rounding direction: flooring output / ceiling required input
    favours the pool relative to exact values.

## Evidence

- `logs/harness.log` — unedited output with full results SHA-256.
- `logs/clean-copy.log` — byte-identical clean-copy rerun (`cmp`).
- `logs/tamper.log` — manifest verification fails after tampering.
- `MANIFEST.sha256` — verify with `sha256sum -c MANIFEST.sha256`.
- `bash verify_upstream.sh` — pinned-commit check via GitHub API.
- `INDEX.md` — claim-to-case index. `ci-evidence.md` — CI status.

## Scope limits

Exact-arithmetic model of the documented formulas; upstream amount
types, rounding modes per asset type, and auction-slot timing rules
are cited but not reproduced beyond the fee-discount direction.
