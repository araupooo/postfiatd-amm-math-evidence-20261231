# Claim-case index

| Claim | Harness cases | Source (pinned 0085a1ff885d6a446369cf73a4430f75af22be55) |
|---|---|---|
| Fee factor f=1-tfee/100000 | fee_factor_* | AMMHelpers.h swap derivations |
| Spot price = O/I | spot_* | AMMHelpers.h |
| Swap-in exact formula | swap_in_* | AMMHelpers.h swapAssetIn |
| Invariant preserved / grows with fee | invariant_* | AMMHelpers.h |
| Price impact monotonic | price_impact_*, effective_price_* | AMMHelpers.h |
| Swap-out inverse | swap_out_* | AMMHelpers.h swapAssetOut |
| Auction-slot fee discount direction | swap_in_auction_discount_* | AMMHelpers.h ammAuctionTimeSlotFee |
| LP initial sqrt issuance | lp_initial_* | AMMHelpers.h ammLPTokens |
| LP proportional deposit/redeem | lp_deposit_*, lp_redeem_*, lp_roundtrip_* | AMMHelpers.h adjustLPToken |
| Single-asset vs balanced | lp_single_asset_* | AMMDeposit.cpp |
| Empty/one-sided/zero guards | empty_pool_*, one_sided_*, zero_amount_* | AMMCreate.cpp |
| Rounding favours pool | floor_output_*, ceil_input_* | AMMHelpers.h |

Evidence files: REPORT.md, harness.py, logs/harness.log,
logs/clean-copy.log, logs/clean-copy-check.log, logs/upstream-pin.log,
logs/tamper.log, MANIFEST.sha256, verify_upstream.sh, ci-evidence.md.
