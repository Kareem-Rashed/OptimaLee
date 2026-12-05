import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from parse import tokenize, parse_tokens
import router


def load(path):
    return parse_tokens(tokenize(path))


def total_cost(result, via_cost):
    wl = 0
    vias = 0
    for branches in result.values():
        for branch in branches:
            for i in range(1, len(branch)):
                if branch[i][2] != branch[i - 1][2]:
                    vias += 1
                else:
                    wl += 1
    return wl, vias, wl + via_cost * vias


def other_pin_points(pins_of, name):
    pts = set()
    for other, pins in pins_of.items():
        if other != name:
            for (x, y) in pins:
                pts.add((x, y, 1))
    return pts


def route_in_order(net_router, nets, W, H, blocked, via_cost, order, stats=None):
    """Route nets in the given order with DR1/DR3 between nets.
    Returns (result, None) on success or (partial_result, failed_name)."""
    pins_of = dict(nets)
    used = set()
    forbidden = set()
    result = {}
    for name in order:
        net_blocked = blocked | used | other_pin_points(pins_of, name)
        branches = net_router(pins_of[name], W, H, net_blocked, via_cost, forbidden, stats)
        if branches is None:
            return result, name
        result[name] = branches
        for branch in branches:
            used.update(branch)
        router.add_forbidens(branches, forbidden)
    return result, None


def move_to_front(net_router, nets, W, H, blocked, via_cost, max_attempts=100, stats=None):
    order = [name for name, _ in nets]
    ripups = 0
    for _ in range(max_attempts):
        result, failed = route_in_order(net_router, nets, W, H, blocked, via_cost, order, stats)
        if failed is None:
            return result, order, ripups
        order.remove(failed)
        order.insert(0, failed)
        ripups += 1
    return None


def lee_net_router(pins, W, H, blocked, via_cost, forbidden, stats=None):
    """The baseline: the same steps as router.Route_Net, using router.dijkstra and
    router.traceback, but also counting how many grid points each search labels."""
    pins3 = [(x, y, 1) for (x, y) in pins]
    tree = {pins3[0]}
    branches = []
    for k in range(1, len(pins3)):
        target = pins3[k]
        net_blocked = set(blocked)
        for j in range(k + 1, len(pins3)):
            net_blocked.add(pins3[j])
        labels = router.dijkstra(tree, W, H, net_blocked, via_cost, forbidden)
        if stats is not None:
            stats.setdefault("labeled", []).append(len(labels))
        branch = router.traceback(labels, target, W, H, net_blocked, via_cost, forbidden)
        if branch is None:
            return None
        branches.append(branch)
        tree.update(branch)
    return branches


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.ms = (time.perf_counter() - self.t0) * 1000
