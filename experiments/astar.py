"""Alternative 1: A* search instead of Lee's full Dijkstra wavefront.

Lee labels every reachable grid point before tracing back. A* searches from the
same multi-source tree but orders the heap by g + h, where h is a lower bound
on the remaining cost to the target, and stops as soon as the target is popped.
Same optimal branch cost, far fewer labeled points.

Heuristic (admissible on this grid):
    h = |dx| + |dy| + VIA_COST * v
    v = 2 if the point is on M1 and dy != 0 (must go up to M2 and back down)
        |l - 1| otherwise (the target pin is on M1)

Usage:
    python3 experiments/astar.py FILE [FILE ...]
"""
import heapq
import sys

from common import load, total_cost, move_to_front, lee_net_router, Timer
import router


def heuristic(p, target, via_cost):
    x, y, l = p
    tx, ty, _ = target
    dx = abs(x - tx)
    dy = abs(y - ty)
    if l == 1 and dy != 0:
        v = 2
    else:
        v = abs(l - 1)
    return dx + dy + via_cost * v


def astar_branch(tree, target, W, H, blocked, via_cost, forbidden):
    g = {}
    parent = {}
    heap = []
    for p in tree:
        g[p] = 0
        parent[p] = None
        heapq.heappush(heap, (heuristic(p, target, via_cost), 0, p))

    while heap:
        f, cost, p = heapq.heappop(heap)
        if cost > g[p]:
            continue
        if p == target:
            path = [p]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            path.reverse()
            return path, len(g)
        x, y, l = p
        for move in router.MOVES:
            if not router.is_valid(x, y, l, move, W, H, blocked, forbidden):
                continue
            dx, dy, dl = move
            q = (x + dx, y + dy, l + dl)
            step = via_cost if dl else 1
            nc = cost + step
            if q not in g or nc < g[q]:
                g[q] = nc
                parent[q] = p
                heapq.heappush(heap, (nc + heuristic(q, target, via_cost), nc, q))
    return None, len(g)


def astar_net_router(pins, W, H, blocked, via_cost, forbidden, stats=None):
    pins3 = [(x, y, 1) for (x, y) in pins]
    tree = {pins3[0]}
    branches = []
    for k in range(1, len(pins3)):
        target = pins3[k]
        net_blocked = set(blocked)
        for j in range(k + 1, len(pins3)):
            net_blocked.add(pins3[j])
        branch, labeled = astar_branch(tree, target, W, H, net_blocked, via_cost, forbidden)
        if stats is not None:
            stats.setdefault("labeled", []).append(labeled)
        if branch is None:
            return None
        branches.append(branch)
        tree.update(branch)
    return branches


def run(path):
    W, H, via_cost, blocked, nets = load(path)
    rows = []
    for label, net_router in (("lee", lee_net_router), ("astar", astar_net_router)):
        stats = {}
        with Timer() as t:
            out = move_to_front(net_router, nets, W, H, blocked, via_cost, stats=stats)
        if out is None:
            rows.append((label, "FAIL", "-", "-", "-", sum(stats.get("labeled", [])), f"{t.ms:.1f}"))
            continue
        result, order, ripups = out
        wl, vias, cost = total_cost(result, via_cost)
        labeled = stats.get("labeled", [])
        rows.append((label, cost, wl, vias, ripups, sum(labeled), f"{t.ms:.1f}"))
    return rows


def main():
    files = sys.argv[1:]
    if not files:
        print(__doc__)
        sys.exit(1)
    print(f"{'file':<28}{'method':<8}{'cost':>6}{'WL':>6}{'vias':>6}{'ripups':>8}{'labeled':>10}{'ms':>9}")
    for path in files:
        name = path.split("/")[-1]
        for row in run(path):
            label, cost, wl, vias, ripups, labeled, ms = row
            print(f"{name:<28}{label:<8}{cost!s:>6}{wl!s:>6}{vias!s:>6}{ripups!s:>8}{labeled:>10}{ms:>9}")


if __name__ == "__main__":
    main()
