# H2, second hold-out

Protocol committed before these figures were computed: docs/H2_PREREGISTRATION_2.md.

Pool-days from 2026-09-25 to 2026-12-22.

## 1. The adjustment

| Set, adjustment | Pool-days compared | Beyond 1% before | Positive fixed | Negative fixed | Inside before, broken | Flagged before | Flagged after | r |
|---|---|---|---|---|---|---|---|---|
| Revalue displaced swaps only (primary) | 352 | 66 | 22 of 33 | 30 of 33 | 1 of 286 | 31 | 9 | +0.323 |
| Revalue every swap | 352 | 66 | 22 of 33 | 30 of 33 | 1 of 286 | 31 | 9 | +0.322 |

Placebo over 20 seeds: pool-days fixed min 0, median 0, max 1; broken min 0, median 0, max 0.

## 2. The rule

- A: holds
- B: holds
- C: fails
- D: holds

**MIXED**

## 3. Per pool, displaced swaps only

| Set, adjustment | Pool-days compared | Beyond 1% before | Positive fixed | Negative fixed | Inside before, broken | Flagged before | Flagged after | r |
|---|---|---|---|---|---|---|---|---|
| wstETH/USDC 0.3% | 88 | 8 | 1 of 3 | 4 of 5 | 1 of 80 | 1 | 1 | +0.972 |
| wstETH/USDC 0.05% | 88 | 33 | 14 of 17 | 15 of 16 | 0 of 55 | 5 | 1 | +0.770 |
| USDC/WETH 0.05% | 88 | 3 | 1 of 2 | 0 of 1 | 0 of 85 | 3 | 2 | -0.031 |
| USDC/WETH 0.01% | 88 | 22 | 6 of 11 | 11 of 11 | 0 of 66 | 22 | 5 | +0.623 |

## 4. The pool-days beyond both thresholds, one by one

| pool | date | rel diff | abs diff USD | displaced swaps | rel diff, displaced only | inside 1% after |
|---|---|---|---|---|---|---|
| wstETH/USDC 0.3% | 2026-10-29 | +16.43% | 13,067 | 29 | +14.83% | no |
| wstETH/USDC 0.05% | 2026-10-04 | -12.63% | -1,077 | 17 | -0.17% | yes |
| wstETH/USDC 0.05% | 2026-10-22 | +20.13% | 2,350 | 5 | +0.03% | yes |
| wstETH/USDC 0.05% | 2026-10-29 | +11.10% | 6,775 | 61 | +8.50% | no |
| wstETH/USDC 0.05% | 2026-11-19 | +18.29% | 1,956 | 15 | +0.03% | yes |
| wstETH/USDC 0.05% | 2026-11-29 | -36.90% | -5,007 | 16 | +0.11% | yes |
| USDC/WETH 0.05% | 2026-10-29 | +5.19% | 12,995,061 | 69 | +5.60% | no |
| USDC/WETH 0.05% | 2026-10-31 | +5.15% | 3,541,948 | 12 | +0.03% | yes |
| USDC/WETH 0.05% | 2026-12-04 | -1.29% | -2,324,919 | 496 | -1.69% | no |
| USDC/WETH 0.01% | 2026-10-04 | +1.89% | 992,288 | 9 | +0.02% | yes |
| USDC/WETH 0.01% | 2026-10-10 | -3.45% | -1,444,242 | 19 | +0.04% | yes |
| USDC/WETH 0.01% | 2026-10-13 | -1.06% | -640,787 | 6 | -0.02% | yes |
| USDC/WETH 0.01% | 2026-10-14 | -1.52% | -1,168,872 | 42 | -0.03% | yes |
| USDC/WETH 0.01% | 2026-10-19 | -1.08% | -526,318 | 23 | -0.03% | yes |
| USDC/WETH 0.01% | 2026-10-27 | +5.12% | 2,308,522 | 25 | +0.02% | yes |
| USDC/WETH 0.01% | 2026-10-29 | +4.56% | 7,999,701 | 206 | +4.69% | no |
| USDC/WETH 0.01% | 2026-10-30 | +2.27% | 4,993,492 | 188 | +0.11% | yes |
| USDC/WETH 0.01% | 2026-10-31 | +2.34% | 3,390,055 | 78 | +0.03% | yes |
| USDC/WETH 0.01% | 2026-11-15 | -1.49% | -530,447 | 51 | +0.03% | yes |
| USDC/WETH 0.01% | 2026-11-18 | -1.59% | -446,424 | 59 | +0.00% | yes |
| USDC/WETH 0.01% | 2026-11-25 | +5.60% | 1,064,683 | 44 | +8.10% | no |
| USDC/WETH 0.01% | 2026-12-02 | -1.87% | -350,256 | 53 | +0.02% | yes |
| USDC/WETH 0.01% | 2026-12-06 | +4.14% | 983,067 | 132 | +0.02% | yes |
| USDC/WETH 0.01% | 2026-12-10 | +6.95% | 452,061 | 67 | +11.90% | no |
| USDC/WETH 0.01% | 2026-12-11 | -1.29% | -77,207 | 93 | +0.00% | yes |
| USDC/WETH 0.01% | 2026-12-12 | +2.24% | 100,999 | 59 | +0.01% | yes |
| USDC/WETH 0.01% | 2026-12-13 | -1.60% | -57,521 | 32 | +0.01% | yes |
| USDC/WETH 0.01% | 2026-12-14 | -2.50% | -206,947 | 96 | -0.02% | yes |
| USDC/WETH 0.01% | 2026-12-17 | -3.27% | -264,319 | 113 | +0.10% | yes |
| USDC/WETH 0.01% | 2026-12-18 | +1.92% | 163,820 | 111 | +1.93% | no |
| USDC/WETH 0.01% | 2026-12-19 | +5.97% | 486,744 | 79 | +11.30% | no |
