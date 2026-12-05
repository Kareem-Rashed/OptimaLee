"""Generate random maze-router inputs in the course's file format.

Usage:
    python3 experiments/gen.py OUT_DIR [--sizes 10 15 20 25 30] [--seeds 3] [--via 2]

For each size N it writes an N x round(0.75 N) grid with a few blocks and
about N/2 nets of 2 to 4 pins, all pins on distinct M1 points outside blocks.
"""
import argparse
import os
import random


def make_case(W, H, n_nets, via_cost, rng):
    blocked = set()
    blocks = []
    for _ in range(max(1, (W * H) // 60)):
        layer = rng.choice(["1", "2", "3", "*"])
        bw = rng.randint(1, max(1, W // 6))
        bh = rng.randint(1, max(1, H // 6))
        x1 = rng.randint(0, W - bw)
        y1 = rng.randint(0, H - bh)
        x2, y2 = x1 + bw - 1, y1 + bh - 1
        blocks.append((layer, x1, y1, x2, y2))
        if layer in ("1", "*"):
            for x in range(x1, x2 + 1):
                for y in range(y1, y2 + 1):
                    blocked.add((x, y))

    taken = set()
    nets = []
    for i in range(n_nets):
        k = rng.choice([2, 2, 3, 3, 4])
        pins = []
        tries = 0
        while len(pins) < k and tries < 1000:
            tries += 1
            p = (rng.randrange(W), rng.randrange(H))
            if p in taken or p in blocked:
                continue
            taken.add(p)
            pins.append(p)
        if len(pins) >= 2:
            nets.append((f"N{i + 1}", pins))

    lines = [f"# generated: {W}x{H}, {len(nets)} nets",
             f".grid {W} {H}", f".via_cost {via_cost}"]
    for b in blocks:
        lines.append(".block " + " ".join(str(v) for v in b))
    for name, pins in nets:
        coords = " ".join(f"{x} {y}" for x, y in pins)
        lines.append(f".net {name} {coords}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--sizes", type=int, nargs="+", default=[10, 15, 20, 25, 30])
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--via", type=int, default=2)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    for n in args.sizes:
        W, H = n, max(4, round(0.75 * n))
        for s in range(args.seeds):
            rng = random.Random(1000 * n + s)
            text = make_case(W, H, max(3, n // 2), args.via, rng)
            path = os.path.join(args.out_dir, f"gen_{n:02d}_s{s}.txt")
            with open(path, "w") as f:
                f.write(text)
            print(path)


if __name__ == "__main__":
    main()
