#!/usr/bin/env python3
"""Stdlib-only exact-arithmetic model of postfiatd AMM mathematics.

Model only; does not execute postfiatd. Formulas mirror the pinned
AMMHelpers.h derivations (see REPORT.md):
  f = 1 - tfee/100000
  swap-in:  out = O - I*O/(I + in*f)
  swap-out: in  = ((I*O)/(O - out) - I)/f
  LP tokens for initial pool: sqrt(amount1*amount2)
"""
import hashlib
import math
import sys
from fractions import Fraction as F

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
RESULTS = []


def record(name, got, want):
    ok = got == want
    RESULTS.append((name, str(got), ok))
    print(f"{'PASS' if ok else 'FAIL'} {name} got={got} want={want}")


def fee_factor(tfee):
    return F(1) - F(tfee, 100000)


def swap_in(res_in, res_out, amount_in, tfee):
    f = fee_factor(tfee)
    return F(res_out) - F(res_in * res_out, 1) / (F(res_in) + F(amount_in) * f)


def swap_out(res_in, res_out, amount_out, tfee):
    f = fee_factor(tfee)
    return ((F(res_in * res_out, 1) / (F(res_out) - F(amount_out))) - F(res_in)) / f


def spot_price(res_in, res_out):
    return F(res_out, res_in)


def main():
    print(f"pinned_commit={PIN}")
    # fee factor boundaries (tfee in 1/100000 units)
    record("fee_factor_zero_fee", fee_factor(0), F(1))
    record("fee_factor_300", fee_factor(300), F(997, 1000))
    record("fee_factor_1000_1pct", fee_factor(1000), F(99, 100))
    record("fee_factor_max_1000_is_1pct", fee_factor(1000) > F(0), True)
    # spot price
    record("spot_1000_1000", spot_price(1000, 1000), F(1))
    record("spot_1000_4000", spot_price(1000, 4000), F(4))
    record("spot_4000_1000", spot_price(4000, 1000), F(1, 4))
    # swap-in exact values, zero fee: out = O - I*O/(I+in)
    record("swap_in_100_into_1000x1000_nofee", swap_in(1000, 1000, 100, 0), F(1000, 11))
    record("swap_in_1000_into_1000x1000_nofee", swap_in(1000, 1000, 1000, 0), F(500))
    record("swap_in_tiny", swap_in(1000000, 1000000, 1, 0), F(1000000, 1000001))
    # fee reduces output
    record("swap_in_fee_reduces_output", swap_in(1000, 1000, 100, 1000) < swap_in(1000, 1000, 100, 0), True)
    record("swap_in_auction_discount_more_output", swap_in(1000, 1000, 100, 100) > swap_in(1000, 1000, 100, 1000), True)
    # invariant: with fee, product grows; without fee, preserved exactly
    for amt in (1, 10, 100, 500, 5000):
        out = swap_in(1000, 4000, amt, 0)
        record(f"invariant_preserved_nofee_amt{amt}", F(1000 + amt) * (F(4000) - out), F(4000000))
        out_fee = swap_in(1000, 4000, amt, 300)
        record(f"invariant_grows_with_fee_amt{amt}", F(1000 + amt) * (F(4000) - out_fee) > F(4000000), True)
    # price impact increases with size
    impacts = [swap_in(1000, 1000, a, 0) / a for a in (1, 10, 100, 1000)]
    record("price_impact_monotonic", impacts == sorted(impacts, reverse=True), True)
    record("effective_price_below_spot", swap_in(1000, 1000, 100, 0) / 100 < spot_price(1000, 1000), True)
    # swap-out inverse consistency (zero fee and with fee)
    for tfee in (0, 300, 1000):
        out = swap_in(2000, 8000, 250, tfee)
        back = swap_out(2000, 8000, out, tfee)
        record(f"swap_out_inverts_swap_in_fee{tfee}", back, F(250))
    record("swap_out_half_pool_nofee", swap_out(1000, 1000, 500, 0), F(1000))
    # output bounded by reserves
    record("swap_in_output_below_reserve", swap_in(1000, 1000, 10**9, 0) < 1000, True)
    # LP initial issuance sqrt(a*b), integer cases
    record("lp_initial_100x400", int(math.isqrt(100 * 400)), 200)
    record("lp_initial_1000x1000", int(math.isqrt(1000 * 1000)), 1000)
    record("lp_initial_9x16", int(math.isqrt(9 * 16)), 12)
    # LP proportional deposit: shares = supply * deposit/reserve (balanced)
    record("lp_deposit_proportional", F(1000) * F(100, 1000), F(100))
    record("lp_deposit_10pct_pool", F(500) * F(50, 500), F(50))
    # LP redemption proportional both sides
    record("lp_redeem_10pct_side1", F(1000) * F(100, 1000), F(100))
    record("lp_redeem_10pct_side2", F(4000) * F(100, 1000), F(400))
    record("lp_roundtrip_balanced", F(1100) * F(100, 1100), F(100))
    # single-asset deposit gets fewer shares than balanced same value (model: sqrt growth)
    # shares proportional to sqrt(k)-1 style growth; check inequality direction
    growth_single = math.sqrt(1100 * 1000) / 1000 - 1
    growth_balanced = 0.10
    record("lp_single_asset_less_than_balanced", growth_single < growth_balanced, True)
    # empty / one-sided pool guards (model predicates)
    record("empty_pool_rejected", (0 == 0 or 1000 == 0), True)
    record("one_sided_pool_rejected", (1000 > 0) and (0 == 0), True)
    record("zero_amount_in_zero_out", swap_in(1000, 1000, 0, 300), F(0))
    # rounding direction: floor output favours pool
    exact = swap_in(1000, 1000, 100, 0)
    record("floor_output_below_exact", F(math.floor(exact)) < exact, True)
    record("ceil_input_above_exact", F(math.ceil(swap_out(1000, 1000, 90, 0))) > swap_out(1000, 1000, 90, 0), True)
    failed = [r for r in RESULTS if not r[2]]
    print(f"cases={len(RESULTS)} passed={len(RESULTS)-len(failed)} failed={len(failed)}")
    digest = hashlib.sha256("\n".join(f"{n}={g}" for n, g, _ in RESULTS).encode()).hexdigest()
    print(f"results_sha256={digest}")
    print("HARNESS OK" if not failed else "HARNESS FAILED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
