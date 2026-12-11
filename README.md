# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ilhamnurkarim7676-debug/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ilhamnurkarim7676-debug/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only) for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty, $2 in USDC. It reads a batch of knapsack instances and writes the maximum achievable value per case. Every case is solved exactly, with the cheapest exact method picked per case: meet-in-the-middle for small item counts, a DP over capacities or over total value for bounded cases, and a Pareto-frontier DP when both tables are large. Items are pruned first by an exact dominance rule (per weight, only the best-valued items that can fit are kept). Deterministic: two runs write byte-identical answers.

## Run it

```sh
python3 main.py
```

- Runtime: **Python 3.13**, standard library only, no network, nothing to install.
- Input: the single file in `/input/<id>.in` — first line `T`, then per case a line `N W` followed by `N` lines `weight value`.
- Output: `/output/<id>.out` — one line per case, the maximum total value within capacity `W`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hhqtckcr&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
