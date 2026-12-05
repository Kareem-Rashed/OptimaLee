"""Alternative 2: regret-based dynamic net ordering.

Baseline (run.py): route in file order, and when a net fails move it to the
front and start over (reactive).

Regret ordering (proactive), borrowed from regret heuristics in vehicle routing:
  1. Route every net alone (only blocks and other nets' pins in the way):
     its solo cost.
  2. Repeatedly, for every unrouted net, compute its best cost given the nets
     already routed. regret = current cost - solo cost, or infinity if it
     cannot be routed any more.
  3. Route the net with the highest regret next (it is being squeezed most).
     Ties: the larger solo cost first, then file order.
  4. If the chosen net cannot be routed, fall back to move-to-front with the
     regret order as the starting order.

Usage:
    python3 experiments/regret.py FILE [FILE ...]
"""
import math
import sys

from common import (load, total_cost, move_to_front, route_in_order,
                    lee_net_router, other_pin_points, Timer)
import router


def net_cost(branches, via_cost):
    wl = vias = 0
    for branch in branches:
        for i in range(1, len(branch)):
            if branch[i][2] != branch[i - 1][2]:
                vias += 1
            else:
                wl += 1
    return wl + via_cost * vias


def regret_order(nets, W, H, blocked, via_cost, stats):
    pins_of = dict(nets)
    file_index = {name: i for i, (name, _) in enumerate(nets)}

    solo = {}
    for name, pins in nets:
        b = blocked | other_pin_points(pins_of, name)
        br = lee_net_router(pins, W, H, b, via_cost, set(), stats)
        solo[name] = net_cost(br, via_cost) if br is not None else math.inf

    used = set()
    forbidden = set()
    remaining = [name for name, _ in nets]
    order = []
    while remaining:
        best = None
        best_key = None
        for name in remaining:
            b = blocked | used | other_pin_points(pins_of, name)
            br = lee_net_router(pins_of[name], W, H, b, via_cost, forbidden, stats)
            stats["route_calls"] = stats.get("route_calls", 0) + 1
            if br is None:
                regret = math.inf
            else:
                regret = net_cost(br, via_cost) - solo[name]
            key = (regret, solo[name], -file_index[name])
            if best_key is None or key > best_key:
                best_key = key
                best = (name, br)
        name, br = best
        order.append(name)
        remaining.remove(name)
        if br is None:
            order.extend(remaining)
            return order, False
        for branch in br:
            used.update(branch)
        router.add_forbidens(br, forbidden)
    return order, True


def regret_route(nets, W, H, blocked, via_cost, stats):
    order, ok = regret_order(nets, W, H, blocked, via_cost, stats)
    result, failed = route_in_order(lee_net_router, nets, W, H, blocked, via_cost, order)
    if failed is None:
        return result, order, 0
    by_name = dict(nets)
    reordered = [(n, by_name[n]) for n in order]
    out = move_to_front(lee_net_router, reordered, W, H, blocked, via_cost)
    return out


def run(path):
    W, H, via_cost, blocked, nets = load(path)
    rows = []

    stats = {}
    with Timer() as t:
        out = move_to_front(lee_net_router, nets, W, H, blocked, via_cost)
    rows.append(("move-to-front", out, t.ms, via_cost))

    stats = {}
    with Timer() as t:
        out = regret_route(nets, W, H, blocked, via_cost, stats)
    rows.append(("regret", out, t.ms, via_cost))
    return rows


def main():
    files = sys.argv[1:]
    if not files:
        print(__doc__)
        sys.exit(1)
    print(f"{'file':<28}{'method':<15}{'cost':>6}{'WL':>6}{'vias':>6}{'ripups':>8}{'ms':>9}  order")
    for path in files:
        name = path.split("/")[-1]
        for label, out, ms, via_cost in run(path):
            if out is None:
                print(f"{name:<28}{label:<15}{'FAIL':>6}{'-':>6}{'-':>6}{'-':>8}{ms:>9.1f}")
                continue
            result, order, ripups = out
            wl, vias, cost = total_cost(result, via_cost)
            print(f"{name:<28}{label:<15}{cost:>6}{wl:>6}{vias:>6}{ripups:>8}{ms:>9.1f}  {' '.join(order)}")


if __name__ == "__main__":
    main()
