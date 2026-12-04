#!/usr/bin/env python3
"""Undervisited Radar — rank the next Roblox breakout.

Reads one snapshot of game records and writes the games under 25,000
total visits most likely to pass 100,000 visits within the 30 days
after the snapshot, likeliest first (at most 10).

How it reads a game: the future is in the SHAPE of the last 14 days,
not in the last day alone. A single huge day after flat days is a
one-off spike that fades within days; a level that keeps rising is
what carries a game to 100k. So the daily level is the median of the
last three non-zero days (one spike day cannot move it) and the trend
is the Theil-Sen slope of the log daily counts over the non-zero days
(one outlier day cannot move it either). The level is projected 30
days forward at the shrunk, capped trend and added to the visits so
far. Games older than 60 days never broke out in the practice data,
so they are left out. A game is only picked when its projection
reaches 100,000; when nothing does, the answer is an empty list,
which is the right answer for a week where nothing breaks out.
"""

import json
import math
import os
import sys

MAX_PICKS = 10
ELIGIBLE_VISITS = 25000
TARGET_VISITS = 100000
MAX_AGE_DAYS = 60
DAYS_AHEAD = 30
SLOPE_SHRINK = 0.7
SLOPE_CAP = 0.10
SLOPE_FLOOR = -0.02


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return 0.0
    if n % 2:
        return float(s[n // 2])
    return (s[n // 2 - 1] + s[n // 2]) / 2.0


def theil_sen(days):
    """Median pairwise slope of log daily visits over non-zero days."""
    pts = [(i, math.log(v)) for i, v in enumerate(days) if v > 0]
    if len(pts) < 3:
        return 0.0
    slopes = []
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            dx = pts[b][0] - pts[a][0]
            if dx:
                slopes.append((pts[b][1] - pts[a][1]) / dx)
    return median(slopes) if slopes else 0.0


def projected_final(game):
    days = game["daily_visits"]
    nonzero = [v for v in days if v > 0]
    level = median(nonzero[-3:]) if nonzero else 0.0
    slope = theil_sen(days) * SLOPE_SHRINK
    slope = max(SLOPE_FLOOR, min(slope, SLOPE_CAP))
    total = 0.0
    daily = level
    for _ in range(DAYS_AHEAD):
        total += daily
        daily *= math.exp(slope)
    return game["visits"] + total


def rank(snapshot):
    scored = []
    for game in snapshot["games"]:
        if game["visits"] >= ELIGIBLE_VISITS:
            continue
        if game["days_since_release"] > MAX_AGE_DAYS:
            continue
        proj = projected_final(game)
        if proj >= TARGET_VISITS:
            scored.append((proj, game["id"]))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [gid for _, gid in scored[:MAX_PICKS]]


def run(in_path, out_path):
    with open(in_path, encoding="utf-8") as f:
        snapshot = json.load(f)
    ranked = rank(snapshot)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": ranked}) + "\n")


def main(argv):
    if len(argv) >= 3:
        run(argv[1], argv[2])
        return
    if len(argv) == 2:
        run(argv[1], "/output/" + os.path.basename(argv[1]).replace(".in", ".out"))
        return
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                run(os.path.join(in_dir, name),
                    os.path.join(out_dir, name[:-3] + ".out"))
        return
    raise SystemExit("usage: main.py <snapshot.in> [answer.out]")


if __name__ == "__main__":
    main(sys.argv)
