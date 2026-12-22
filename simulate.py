#!/usr/bin/env python3
"""Deterministic 1,000,000-round Monte Carlo RTP simulations.

Games: dice, plinko, crash. House-edge tiers: 1%, 2%, 3%.
Fixed base seed 20261222; each run uses base_seed + game_index*100 + edge_index*10.
Outputs results/summary.csv and results/summary.json with methodology and per-run data.

Run: python3 simulate.py
"""
import csv
import json
import math
import random
from pathlib import Path

BASE_SEED = 20261222
ROUNDS = 1_000_000
EDGES = [0.01, 0.02, 0.03]
GAMES = ['dice', 'plinko', 'crash']
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'

# 16-row Plinko board, 17 bins; illustrative multiplier ladder normalised to unit
# expected return before the house-edge trim so theoretical RTP = 1 - edge.
PLINKO_PAYOUTS = [100.0, 30.0, 9.0, 4.0, 2.0, 1.0, 0.5, 0.2, 0.2,
                  0.2, 0.5, 1.0, 2.0, 4.0, 9.0, 30.0, 100.0]


def plinko_base_ev():
    n = 16
    ev = 0.0
    for k in range(n + 1):
        p = math.comb(n, k) / (2 ** n)
        ev += p * PLINKO_PAYOUTS[k]
    return ev


PLINKO_BASE_EV = plinko_base_ev()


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


def run_plinko(edge, seed):
    scale = (1.0 - edge) / PLINKO_BASE_EV
    rng = random.Random(seed)
    returned = 0.0
    wins = 0
    for _ in range(ROUNDS):
        # 16-row Plinko is a binomial(16, 0.5) walk; popcount of 16 random bits
        # gives the number of right steps (the bin index) with the same distribution.
        bin_index = rng.getrandbits(16).bit_count()
        payout = PLINKO_PAYOUTS[bin_index] * scale
        if payout >= 1.0:
            wins += 1
        returned += payout
    return wins, returned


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


RUNNERS = {'dice': run_dice, 'plinko': run_plinko, 'crash': run_crash}


def simulate():
    rows = []
    for gi, game in enumerate(GAMES):
        for ei, edge in enumerate(EDGES):
            seed = BASE_SEED + gi * 100 + ei * 10
            wins, returned = RUNNERS[game](edge, seed)
            staked = float(ROUNDS)
            empirical = returned / staked
            theoretical = 1.0 - edge
            stderr = math.sqrt(max(0.0, (returned / staked) * (1.0 - returned / staked)) / ROUNDS)
            rows.append({
                'game': game,
                'house_edge': round(edge, 4),
                'theoretical_rtp': round(theoretical, 6),
                'rounds': ROUNDS,
                'seed': seed,
                'staked': round(staked, 2),
                'returned': round(returned, 2),
                'empirical_rtp': round(empirical, 6),
                'rtp_diff': round(empirical - theoretical, 6),
                'win_rate': round(wins / ROUNDS, 6),
                'notes': {
                    'dice': 'win chance 49.5%, payout (1-edge)/0.495, unit stake',
                    'plinko': '16-row binomial board, 17-bin normalised payout ladder, unit stake',
                    'crash': 'auto cash-out 2.00x, crash=max(1, (1-edge)/(1-u)), unit stake',
                }[game],
            })
    return rows


def main():
    rows = simulate()
    OUT.mkdir(parents=True, exist_ok=True)
    csv_fields = ['game', 'house_edge', 'theoretical_rtp', 'rounds', 'seed', 'staked', 'returned',
                  'empirical_rtp', 'rtp_diff', 'win_rate']
    with (OUT / 'summary.csv').open('w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=csv_fields)
        w.writeheader()
        for row in rows:
            w.writerow({k: row[k] for k in csv_fields})
    payload = {
        'dataset': 'casino-rtp-monte-carlo',
        'rounds_per_run': ROUNDS,
        'base_seed': BASE_SEED,
        'house_edge_tiers': EDGES,
        'games': GAMES,
        'methodology': {
            'dice': 'Unit stake each round; win probability 0.495; payout multiplier (1-edge)/0.495.',
            'plinko': '16-row Plinko board: bin index = popcount of 16 random bits (binomial walk); '
                      f'17-bin payout ladder {PLINKO_PAYOUTS} scaled by (1-edge)/base_EV '
                      f'(base_EV={PLINKO_BASE_EV:.6f}) so theoretical RTP = 1-edge.',
            'crash': 'Unit stake; auto cash-out at 2.00x; crash point max(1, (1-edge)/(1-u)); '
                     'round wins when crash >= 2.00.',
            'seeds': 'Each (game, edge) run uses base_seed + game_index*100 + edge_index*10; '
                     'Python random.Random is deterministic across runs.',
            'returned': 'Sum of payouts per unit stake over all rounds; empirical_rtp = returned / rounds.',
        },
        'results': [{k: v for k, v in row.items() if k != 'notes'} for row in rows],
        'row_notes': {f'{r["game"]}:{r["house_edge"]}': r['notes'] for r in rows},
    }
    (OUT / 'summary.json').write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    print(f'wrote {len(rows)} runs to {OUT / "summary.csv"} and summary.json')


if __name__ == '__main__':
    main()
