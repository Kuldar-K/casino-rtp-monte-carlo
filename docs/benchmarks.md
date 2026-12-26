# Benchmarks

## Committed runs

Nine runs, 1,000,000 unit-stake rounds each, from `results/summary.csv`:

| Game | House edge | Seed | Theoretical RTP | Empirical RTP | `rtp_diff` | Win rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dice | 1% | 20261222 | 0.990000 | 0.989014 | -0.000986 | 0.494507 |
| dice | 2% | 20261232 | 0.980000 | 0.978616 | -0.001384 | 0.494301 |
| dice | 3% | 20261242 | 0.970000 | 0.968268 | -0.001732 | 0.494116 |
| plinko | 1% | 20261322 | 0.990000 | 0.989258 | -0.000742 | 0.210149 |
| plinko | 2% | 20261332 | 0.980000 | 0.979131 | -0.000869 | 0.210049 |
| plinko | 3% | 20261342 | 0.970000 | 0.968135 | -0.001865 | 0.209851 |
| crash | 1% | 20261422 | 0.990000 | 0.990904 | +0.000904 | 0.495452 |
| crash | 2% | 20261432 | 0.980000 | 0.980738 | +0.000738 | 0.490369 |
| crash | 3% | 20261442 | 0.970000 | 0.970122 | +0.000122 | 0.485061 |

Staked is `1,000,000.00` in every row. Returned values, to two decimals: dice `989,014.00 / 978,616.12 / 968,267.72`; plinko `989,258.29 / 979,130.82 / 968,135.11`; crash `990,904.00 / 980,738.00 / 970,122.00`.

## Second check: win rates

| Game | Tier | Observed win rate | Expected win rate |
| --- | --- | ---: | ---: |
| dice | all | 0.494507 / 0.494301 / 0.494116 | 0.495 |
| plinko | all | 0.210149 / 0.210049 / 0.209851 | 0.2101 |
| crash | 1% | 0.495452 | 0.495 |
| crash | 2% | 0.490369 | 0.490 |
| crash | 3% | 0.485061 | 0.485 |

Plinko's expected 0.2101 is the binomial mass of the 12 bins whose scaled payout is at least 1.0x (bins `k <= 5` and `k >= 11` of a 16-row board).

## Residuals against the sampling band

| Game | Per-round stdev (approx.) | Standard error at 1,000,000 rounds | Largest observed `|rtp_diff|` | In standard errors |
| --- | ---: | ---: | ---: | ---: |
| dice | 1.00 | 0.0010 | 0.001732 | 1.73 |
| plinko | 1.93–1.97 | 0.0019–0.0020 | 0.001865 | 0.97 |
| crash | 1.00 | 0.0010 | 0.000904 | 0.90 |

Every observed difference sits inside about two standard errors, which is what an unbiased simulator looks like at this sample size.

## Reproducing

```bash
python3 simulate.py
git diff --stat        # expected: empty
```

`simulate.py` rewrites both result files from `BASE_SEED = 20261222`, `ROUNDS = 1_000_000` and `random.Random`. Re-running on a different machine with a different Python version may produce different streams from `random.Random`; the committed files are the reference.

## Notebook

`notebooks/demo.ipynb` plots the convergence of empirical RTP against theory over sample sizes from 10,000 to 1,000,000 rounds for all nine game/tier combinations, and prints the committed table:

<https://colab.research.google.com/github/Kuldar-K/casino-rtp-monte-carlo/blob/main/notebooks/demo.ipynb>
