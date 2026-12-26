# Methodology

## Experiment design

| Constant | Value |
| --- | --- |
| `BASE_SEED` | `20261222` |
| `ROUNDS` | `1_000_000` per run |
| `EDGES` | `[0.01, 0.02, 0.03]` |
| `GAMES` | `['dice', 'plinko', 'crash']` |
| Per-run seed | `BASE_SEED + game_index*100 + edge_index*10` |
| Stake | one unit per round |
| RTP | `returned / (rounds * 1.0)` |

That yields the nine seeds `20261222`, `20261232`, `20261242` (dice), `20261322`, `20261332`, `20261342` (plinko) and `20261422`, `20261432`, `20261442` (crash). Each run uses Python's `random.Random(seed)`, which is deterministic across runs and machines for the same interpreter family, and the committed outputs are the regression test.

## Dice

Unit stake each round; win probability 0.495; payout multiplier `(1 - edge) / 0.495`; a win is `rng.random() < 0.495`.

```python
def run_dice(edge, seed):
    win_chance = 0.495
    multiplier = (1.0 - edge) / win_chance
    rng = random.Random(seed)
    returned = 0.0
    wins = 0
    for _ in range(ROUNDS):
        if rng.random() < win_chance:
            wins += 1
            returned += multiplier
    return wins, returned
```

`win_chance * multiplier = 1 - edge`, so theoretical RTP is `1 - edge` and the theoretical win rate is 0.495.

## Plinko

A 16-row binomial board with 17 bins. Instead of simulating 16 coin flips, the bin index is the popcount of 16 random bits, which has the same binomial(16, 0.5) distribution:

```python
bin_index = rng.getrandbits(16).bit_count()
payout = PLINKO_PAYOUTS[bin_index] * scale
```

with the ladder

```python
PLINKO_PAYOUTS = [100.0, 30.0, 9.0, 4.0, 2.0, 1.0, 0.5, 0.2, 0.2,
                  0.2, 0.5, 1.0, 2.0, 4.0, 9.0, 30.0, 100.0]
```

`PLINKO_BASE_EV` is computed once at import time by summing `math.comb(16, k) / 2**16 * PLINKO_PAYOUTS[k]` over the 17 bins, so the ladder cannot silently drift from its normalisation. For this ladder the base expected value is `0.594696`, and every payout is scaled by `(1 - edge) / PLINKO_BASE_EV`, which makes the theoretical RTP exactly `1 - edge`. Win rate counts payouts `>= 1.0x`: 12 of the 17 bins clear that threshold at all three edge tiers, a theoretical win rate of 0.2101.

## Crash

Unit stake; automatic cash-out at 2.00x. Each round draws `u` and computes `crash = max(1, (1 - edge) / (1 - u))`; the round wins when `crash >= 2.00`.

```python
def run_crash(edge, seed):
    target = 2.0
    rng = random.Random(seed)
    returned = 0.0
    wins = 0
    for _ in range(ROUNDS):
        u = rng.random()
        crash = max(1.0, (1.0 - edge) / (1.0 - u)) if u < 1.0 else 1.0
        if crash >= target:
            wins += 1
            returned += target
    return wins, returned
```

The win probability is `(1 - edge) / 2`, so the 1%, 2% and 3% tiers should hit roughly 49.5%, 49.0% and 48.5% of rounds at 2.00x — a second check beyond RTP.

## Statistical noise

A Monte Carlo RTP estimate is a sample mean. With 1,000,000 unit-stake rounds the standard error is roughly 0.0010–0.0020 depending on the game:

- Dice and crash have a per-round return standard deviation near 1.00, so the standard error of the mean is about 0.0010. A mis-scaled payout ladder or an off-by-one in a win threshold moves RTP by a few tenths of a percent, which is the same size as this band — hence the fixed seeds and committed outputs.
- Plinko has heavier tails from the 100x edge bins, with a per-round standard deviation near 1.93–1.97 and a standard error near 0.0019–0.0020.

`simulate.py` also computes a binomial-style standard error `sqrt(rtp * (1 - rtp) / ROUNDS)` per row, which is a rough guide only: the per-round return distribution is not Bernoulli. The committed CSV carries the point estimates; the notebook shows the convergence path directly.
