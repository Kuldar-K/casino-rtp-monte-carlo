# CLI and API

## Command line

The simulator has no flags. Run it from a clone:

```console
$ python3 simulate.py
wrote 9 runs to /path/to/casino-rtp-monte-carlo/results/summary.csv and summary.json
```

It writes both output files next to the script (`Path(__file__).resolve().parent / 'results'`), creating the directory if needed. There is nothing to install and no dependencies beyond the standard library.

To change the experiment, edit the module constants at the top of `simulate.py`:

| Constant | Default | Effect |
| --- | --- | --- |
| `BASE_SEED` | `20261222` | Base seed; each run adds `game_index*100 + edge_index*10` |
| `ROUNDS` | `1_000_000` | Rounds per run |
| `EDGES` | `[0.01, 0.02, 0.03]` | House-edge tiers |
| `GAMES` | `['dice', 'plinko', 'crash']` | Game families and their output order |
| `PLINKO_PAYOUTS` | 17-value ladder | Plinko multipliers before normalisation |

`PLINKO_BASE_EV` is derived at import time from `PLINKO_PAYOUTS`; do not set it by hand.

## Output schema

`results/summary.csv`, one row per run, columns in this order:

| Column | Meaning |
| --- | --- |
| `game` | `dice`, `plinko` or `crash` |
| `house_edge` | 0.01, 0.02 or 0.03 |
| `theoretical_rtp` | `1 - house_edge` |
| `rounds` | Rounds in the run |
| `seed` | The seed used for that run |
| `staked` | Total staked, one unit per round |
| `returned` | Sum of payouts |
| `empirical_rtp` | `returned / staked`, six decimals |
| `rtp_diff` | `empirical_rtp - theoretical_rtp` |
| `win_rate` | Share of rounds counted as wins |

`results/summary.json` carries the same rows under `results`, plus `dataset`, `rounds_per_run`, `base_seed`, `house_edge_tiers`, `games`, a `methodology` object with one note per game, and `row_notes` keyed as `game:edge`.

```json
{
  "dataset": "casino-rtp-monte-carlo",
  "rounds_per_run": 1000000,
  "base_seed": 20261222,
  "house_edge_tiers": [0.01, 0.02, 0.03],
  "games": ["dice", "plinko", "crash"],
  "methodology": { "...": "..." },
  "results": [{ "...": "..." }],
  "row_notes": { "dice:0.01": "..." }
}
```

## Python API

```python
import simulate

simulate.ROUNDS                  # 1000000
simulate.PLINKO_BASE_EV          # 0.594696

wins, returned = simulate.run_dice(0.01, 20261222)
wins, returned = simulate.run_plinko(0.01, 20261322)
wins, returned = simulate.run_crash(0.01, 20261422)

rows = simulate.simulate()       # list of 9 row dicts, no files written
simulate.main()                  # writes results/summary.csv and results/summary.json
```

| Function | Returns |
| --- | --- |
| `plinko_base_ev()` | Expected value of the unscaled ladder |
| `run_dice(edge, seed)` | `(wins, returned)` over `ROUNDS` rounds |
| `run_plinko(edge, seed)` | `(wins, returned)` over `ROUNDS` rounds |
| `run_crash(edge, seed)` | `(wins, returned)` over `ROUNDS` rounds |
| `simulate()` | Nine row dicts including `notes` |
| `main()` | Writes both result files and prints a one-line summary |

## Convergence checks

The runners read the module-level `ROUNDS`, so a prefix of a run can be measured by lowering it. Because `random.Random(seed)` is a deterministic stream, the first `n` rounds of a 1,000,000-round run are identical to a run with `ROUNDS = n` and the same seed:

```python
import simulate
for n in (10_000, 100_000, 1_000_000):
    simulate.ROUNDS = n
    wins, returned = simulate.run_dice(0.01, 20261222)
    print(n, round(returned / n, 6))
```

That is the pattern used in `notebooks/demo.ipynb` for the convergence chart. Remember to restore `simulate.ROUNDS` afterwards if the same process also calls `simulate.main()`.
