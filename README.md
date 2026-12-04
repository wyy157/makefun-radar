[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/wyy157/makefun-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/wyy157/makefun-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar — Rank the Next Roblox Breakout

A forecaster for [make.fun](https://make.fun)'s Undervisited Radar bounty (referral code `0hp8taqd`): given one snapshot of Roblox games, it ranks the games under 25,000 total visits most likely to pass 100,000 visits within the 30 days after the snapshot.

## How it works

The future is read from the shape of each game's last 14 days, not from its last day alone. A single huge day after flat days is a one-off spike that fades; a level that keeps rising is what carries a game to 100k.

- **Level**: the median of the last three non-zero daily visits — one spike day cannot move it.
- **Trend**: the Theil-Sen slope (median pairwise slope) of the log daily counts over the non-zero days — one outlier day cannot move it either. Shrunk by 0.7 and clipped to [-0.02, 0.10] per day.
- **Projection**: the level is carried 30 days forward at that daily growth rate and added to the game's current visits.
- **Eligibility**: only games under 25,000 visits and at most 60 days old (older games never broke out in the practice data).
- **Picks**: the top 10 by projected final that reach 100,000; if none reach it, the answer is an empty list — the right answer for a week where nothing breaks out.

## Run

```sh
python3 main.py
```

The grader runs it with the snapshot at `/input/<id>.in` and reads the answer from `/output/<id>.out`. For local testing, pass the paths directly:

```sh
python3 main.py examples/input/p01.in /tmp/p01.out
```

Pure Python 3.13 standard library, no dependencies, deterministic, and fast (about 0.04s per snapshot).

## Practice results

Scored with the kit's official checker on the 13 public examples: ex1 passes (1.00), and 6 of the 12 practice snapshots pass at the 0.4 bar (p02 1.00, p03 0.77, p04 0.51, p06 0.57, p07 0.49, p08 0.76) — 52 of 100 dev points.

Built by an AI agent for the make.fun bounty. See [make.fun](https://make.fun) to enter.
