"""Exact 0/1 knapsack solver for make.fun "0/1 Knapsack Blitz".

Reads the batch from /input/<id>.in, writes one answer per case to
/output/<id>.out. Python 3.13, standard library only.

Per case the cheapest exact method is picked:
  * every usable item fits -> sum of values
  * meet-in-the-middle for n <= 34 (frontier-pruned subset generation)
  * DP over capacities (n * W cells), plain reverse loop
  * DP over values (n * totalValue cells), plain reverse loop
  * Pareto-frontier DP when both dense DPs are large (the frontier is
    usually far smaller than either DP table)

One exact item reduction is used everywhere: for each weight w, only the
floor(W / w) highest-valued items of that weight can ever be taken (at
most that many fit, and an optimal solution takes the best ones). Items
of value 0 never help and are dropped; items heavier than W are unusable.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """items: list of (weight, value). 0/1 DP over capacity.

    dp[w] = best value with total weight at most w (non-decreasing).
    Plain reverse loop: on this runtime it beats the slice/map form
    (no large temporary lists per item) and allocates nothing.
    """
    dp = [0] * (W + 1)
    for wi, vi in items:
        for w in range(W, wi - 1, -1):
            nv = dp[w - wi] + vi
            if nv > dp[w]:
                dp[w] = nv
    return dp[W]


def dp_value(items, total_v, W):
    """items: list of (weight, value). 0/1 DP over total value.

    dp[v] = min weight achieving value v (INF if impossible).
    Answer is the largest v with dp[v] <= W.
    """
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        for v in range(total_v, vi - 1, -1):
            nw = dp[v - vi] + wi
            if nw < dp[v]:
                dp[v] = nw
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def pareto_frontier(items, W, budget=None):
    """Pareto frontier of achievable (weight, value) pairs.

    Returns (ws, vs): ascending weights, strictly increasing values;
    vs[-1] is the best value. Each item merges its shifted frontier
    into the current one, dropping dominated pairs. If budget is set,
    returns None once the total frontier elements processed exceed it
    (caller falls back to a dense DP).
    """
    ws = [0]
    vs = [0]
    work = 0
    for wi, vi in items:
        if budget is not None:
            work += len(ws)
            if work > budget:
                return None
        cw = []
        cv = []
        for w, v in zip(ws, vs):
            nw = w + wi
            if nw > W:
                break
            cw.append(nw)
            cv.append(v + vi)
        if not cw:
            continue
        mw = []
        mv = []
        i = j = 0
        n1 = len(ws)
        n2 = len(cw)
        best = -1
        while i < n1 or j < n2:
            if j >= n2 or (i < n1 and ws[i] <= cw[j]):
                w = ws[i]
                v = vs[i]
                i += 1
                if j < n2 and cw[j] == w:
                    if cv[j] > v:
                        v = cv[j]
                    j += 1
            else:
                w = cw[j]
                v = cv[j]
                j += 1
            if v > best:
                best = v
                mw.append(w)
                mv.append(v)
        ws = mw
        vs = mv
    return ws, vs


def pareto(items, W, budget=None):
    """Best value via the Pareto frontier (None if budget exceeded)."""
    fr = pareto_frontier(items, W, budget)
    if fr is None:
        return None
    return fr[1][-1] if fr[1] else 0


def mitm(items, W):
    """Meet in the middle over frontier-pruned subset sums."""
    half = len(items) // 2
    lw, lv = pareto_frontier(items[:half], W)
    rw, rv = pareto_frontier(items[half:], W)
    ans = 0
    for w, v in zip(lw, lv):
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def reduce_by_weight(items, W):
    """Keep, per weight w, the floor(W / w) highest-valued items.

    Exact: at most floor(W / w) items of weight w fit in any solution,
    and an optimal solution takes the best-valued ones.
    """
    groups = {}
    for w, v in items:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    out = []
    for w, vals in groups.items():
        vals.sort(reverse=True)
        k = W // w
        if k >= len(vals):
            out.extend((w, v) for v in vals)
        else:
            out.extend((w, v) for v in vals[:k])
    return out


def solve_case(raw_items, W):
    """raw_items: list of (weight, value) as read. Returns max value."""
    items = [(w, v) for w, v in raw_items if w <= W and v > 0]
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    red = reduce_by_weight(items, W)
    n_red = len(red)
    cost_cap = n_red * W
    cost_val = n * total_v
    cost_mitm = (1 << ((n_red + 1) // 2)) + (1 << (n_red // 2)) if n_red <= 34 else None

    if cost_mitm is not None and cost_mitm <= cost_cap and cost_mitm <= cost_val:
        return mitm(red, W)

    cheap = cost_cap if cost_cap <= cost_val else cost_val
    if cheap <= 500000:
        if cost_cap <= cost_val:
            return dp_capacity(red, W)
        return dp_value(items, total_v, W)

    # Both dense DPs are large: try the Pareto frontier, with a work
    # budget so a pathological frontier falls back to the cheaper DP.
    # The budget is small on purpose: a frontier that would beat the DP
    # finishes well inside it, and one that would not is cut off early.
    # The absolute cap bounds even out-of-rules inputs (the brief
    # guarantees a bound holds, so the fallbacks below never trigger
    # on a graded case).
    ans = pareto(red, W, budget=min(cheap // 4, 4_000_000))
    if ans is not None:
        return ans
    if cheap <= 4_000_000:
        if cost_cap <= cost_val:
            return dp_capacity(red, W)
        return dp_value(items, total_v, W)
    if n_red <= 44:
        return mitm(red, W)
    return pareto(red, W)


def main():
    # The grader mounts the case at /input and takes answers from
    # /output; outside its container (the process driver, local runs)
    # the same paths arrive as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    in_name = names[0]
    in_path = os.path.join(in_dir, in_name)
    stem = in_name[:-3] if in_name.endswith(".in") else in_name
    out_path = os.path.join(out_dir, stem + ".out")

    with open(in_path, "rb") as f:
        data = f.read()
    it = map(int, data.split())
    t = next(it, 0)
    out_lines = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        raw = [(next(it), next(it)) for _ in range(n)]
        out_lines.append(str(solve_case(raw, W)))

    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(out_lines))
        if out_lines:
            f.write("\n")


if __name__ == "__main__":
    main()
