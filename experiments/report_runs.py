"""Report items 1-3 on one case (default: bus.txt), using the main router.

Item 1: total cost, WL, vias, the net order that succeeded and the rip-ups.
Item 2: route again with VIA_COST 1, 2 and 5, and tabulate WL and vias.
Item 3: route with DR3 turned off, list the via pairs that would break DR3,
        compare every net's cost with DR3 on and off, and draw both routings.

Usage:
    python3 experiments/report_runs.py [FILE] [--out experiments/results]
"""
import argparse
import os
import sys

from common import ROOT, load, total_cost
import router

sys.path.insert(0, ROOT)
from run import format_Output, countStats
from draw import draw


def route(nets, W, H, blocked, via_cost):
    out = router.route_all(nets, W, H, blocked, via_cost)
    if out is None:
        return None
    return out


def route_without_dr3(nets, W, H, blocked, via_cost):
    original = router.add_forbidens
    router.add_forbidens = lambda branches, forbidden: None
    try:
        return router.route_all(nets, W, H, blocked, via_cost)
    finally:
        router.add_forbidens = original


def vias_of(result):
    vias = []
    for name, branches in result.items():
        for branch in branches:
            for i in range(1, len(branch)):
                a, b = branch[i - 1], branch[i]
                if a[2] != b[2]:
                    vias.append((name, a[0], a[1], min(a[2], b[2])))
    return vias


def dr3_conflicts(result):
    vias = vias_of(result)
    found = []
    for i in range(len(vias)):
        for j in range(i + 1, len(vias)):
            n1, x1, y1, c1 = vias[i]
            n2, x2, y2, c2 = vias[j]
            if n1 != n2 and c1 == c2 and abs(x1 - x2) <= 1 and abs(y1 - y2) <= 1:
                found.append(((n1, x1, y1), (n2, x2, y2), c1))
    return found


def write_routes(path, nets, result):
    with open(path, "w") as f:
        f.write("\n".join(format_Output(name, result[name]) for name, _ in nets) + "\n")


def net_cost(branches, via_cost):
    wl, vias = countStats(branches)
    return wl, vias, wl + via_cost * vias


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", default=os.path.join(ROOT, "tests/maze/visible/bus.txt"))
    ap.add_argument("--out", default=os.path.join(ROOT, "experiments/results"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    W, H, via_cost, blocked, nets = load(args.file)
    base = os.path.splitext(os.path.basename(args.file))[0]

    print(f"== Item 1: {base}, VIA_COST {via_cost}")
    out = route(nets, W, H, blocked, via_cost)
    if out is None:
        print("routing failed")
        return
    result, order, ripups = out
    wl, vias, cost = total_cost(result, via_cost)
    print(f"cost {cost}   WL {wl}   vias {vias}   rip-ups {ripups}")
    print(f"order that succeeded: {' '.join(order)}")

    print(f"\n== Item 2: VIA_COST sweep")
    print(f"{'VIA_COST':>8}{'WL':>6}{'vias':>6}{'cost':>7}{'ripups':>8}")
    for v in (1, 2, 5):
        o = route(nets, W, H, blocked, v)
        if o is None:
            print(f"{v:>8}  FAIL")
            continue
        r, _, rp = o
        a, b, c = total_cost(r, v)
        print(f"{v:>8}{a:>6}{b:>6}{c:>7}{rp:>8}")

    print(f"\n== Item 3: DR3 on vs off (VIA_COST {via_cost})")
    off = route_without_dr3(nets, W, H, blocked, via_cost)
    if off is None:
        print("routing without DR3 failed")
        return
    result_off, order_off, ripups_off = off
    wl_off, vias_off, cost_off = total_cost(result_off, via_cost)
    print(f"DR3 on : cost {cost}   WL {wl}   vias {vias}")
    print(f"DR3 off: cost {cost_off}   WL {wl_off}   vias {vias_off}")
    print(f"cost added by DR3: {cost - cost_off}")

    conflicts = dr3_conflicts(result_off)
    print(f"\nvia pairs that break DR3 in the DR3-off routing: {len(conflicts)}")
    for (n1, x1, y1), (n2, x2, y2), cut in conflicts:
        print(f"  {n1} via at ({x1},{y1}) and {n2} via at ({x2},{y2}), cut {cut}-{cut + 1}")

    print(f"\nper-net cost (WL + {via_cost} x vias):")
    print(f"{'net':<6}{'DR3 on':>8}{'DR3 off':>9}{'diff':>6}")
    for name, _ in nets:
        on_c = net_cost(result[name], via_cost)[2]
        off_c = net_cost(result_off[name], via_cost)[2]
        mark = "  <- route changed" if result[name] != result_off[name] else ""
        print(f"{name:<6}{on_c:>8}{off_c:>9}{on_c - off_c:>6}{mark}")

    on_routes = os.path.join(args.out, f"{base}_dr3_on.out")
    off_routes = os.path.join(args.out, f"{base}_dr3_off.out")
    write_routes(on_routes, nets, result)
    write_routes(off_routes, nets, result_off)
    for routes in (on_routes, off_routes):
        svg = routes[:-4] + ".svg"
        with open(svg, "w") as f:
            f.write(draw(args.file, routes))
        print(f"wrote {svg}")


if __name__ == "__main__":
    main()
