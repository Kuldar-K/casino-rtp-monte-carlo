# casino-rtp-monte-carlo

[![Docs](https://readthedocs.org/projects/casino-rtp-monte-carlo/badge/?version=latest)](https://casino-rtp-monte-carlo.readthedocs.io/en/latest/)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kuldar-K/casino-rtp-monte-carlo/blob/main/notebooks/demo.ipynb)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25626767.svg)](https://doi.org/10.5281/zenodo.25626767)

Reproducible 1,000,000-round Monte Carlo RTP simulations for three casino game families — Dice, Plinko and Crash — across 1%, 2% and 3% house-edge tiers. MIT licensed, standard-library Python only.

## Files

- `simulate.py` — deterministic simulator; fixed base seed 20261222, 1,000,000 rounds per run, 9 runs total.
- `results/summary.csv` — one row per game/edge run with theoretical vs empirical RTP, seed, staked, returned, win rate.
- `results/summary.json` — same results plus methodology notes.
- `notebooks/demo.ipynb` — executed notebook: RTP convergence charts and the committed table.

Documentation (MkDocs Material, source in `docs/*.md`): https://casino-rtp-monte-carlo.readthedocs.io/en/latest/

## Reproduce

```bash
python3 simulate.py
```

Every run uses `seed = 20261222 + game_index*100 + edge_index*10` and Python's `random.Random`; rerunning produces identical `results/summary.csv` and `results/summary.json`.

## Methodology

- **Dice:** unit stake each round; win chance 49.5%; payout multiplier `(1 - edge) / 0.495`; win if the draw is under 0.495. Theoretical RTP = `1 - edge`.
- **Plinko:** 16-row binomial board. The bin index is the popcount of 16 random bits (equivalent to 16 fair left/right steps). The 17-bin ladder `[100, 30, 9, 4, 2, 1, 0.5, 0.2, 0.2, 0.2, 0.5, 1, 2, 4, 9, 30, 100]` is normalised by its base expected value and the `(1 - edge)` factor, so theoretical RTP = `1 - edge`. Win rate counts payouts >= 1.0x.
- **Crash:** unit stake; automatic cash-out at 2.00x. Each round draws `u` and computes `crash = max(1, (1 - edge) / (1 - u))`; the round wins when `crash >= 2.00`. Theoretical RTP = `1 - edge`.
- **RTP:** `returned / (rounds * 1.0)`. With 1,000,000 rounds, empirical values are expected to sit within roughly ±0.002 of theory.

## Results snapshot (1,000,000 rounds per row)

| Game | Edge | Theoretical RTP | Empirical RTP | Diff |
| --- | ---: | ---: | ---: | ---: |
| Dice | 1% | 0.990000 | 0.989014 | -0.000986 |
| Dice | 2% | 0.980000 | 0.978616 | -0.001384 |
| Dice | 3% | 0.970000 | 0.968268 | -0.001732 |
| Plinko | 1% | 0.990000 | 0.989258 | -0.000742 |
| Plinko | 2% | 0.980000 | 0.979131 | -0.000869 |
| Plinko | 3% | 0.970000 | 0.968135 | -0.001865 |
| Crash | 1% | 0.990000 | 0.990904 | 0.000904 |
| Crash | 2% | 0.980000 | 0.980738 | 0.000738 |
| Crash | 3% | 0.970000 | 0.970122 | 0.000122 |

Full precision and seeds are in `results/summary.csv` and `results/summary.json`.

## Links

- Originals RTP Lab: https://cryptogambling.best/tools/originals-rtp-lab/
- Payout Speed Index: https://cryptogambling.best/payout-speed-index/
- Bonus EV Calculator: https://github.com/Kuldar-K/bonus-ev-calculator

## License

MIT. See `LICENSE`.

## Citation

Archived on Zenodo: concept DOI (all versions) https://doi.org/10.5281/zenodo.25626767 — this release v1.0.0: https://doi.org/10.5281/zenodo.25626768
Archived source snapshot on Software Heritage: `swh:1:snp:00f0565c7310b5d672fb50c16a3f031674a7c1c1`
