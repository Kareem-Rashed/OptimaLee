# OptimaLee

A three-layer Lee maze router in pure Python, built for CSCE 3304 Digital Design II (AUC, Fall 2026), Project 2, Option 4.

It routes multi-pin nets on an `W x H` grid with three metal layers, using vias, preferred wiring directions and a small set of design rules, and prints each net as a tree of branches.

## Usage

```
python3 run.py route FILE          route every net in FILE, print routes to stdout
python3 run.py draw FILE ROUTES    draw the routes as SVG (not implemented yet)
```

Python 3.10 or later, standard library only.

## Input format

```
.grid W H
.via_cost V
.block L x1 y1 x2 y2        L = 1, 2, 3 or * (all layers), rectangle is inclusive
.net NAME x1 y1 x2 y2 ...   two or more pins, all on M1, in connection order
```

Tokens are whitespace-separated, and `#` starts a comment.

## Model

- A grid point is `(x, y, l)`: x east, y north, layer 1 to 3.
- M1 and M3 run east-west, M2 runs north-south. A wire step costs 1.
- A via moves one layer up or down at the same `(x, y)` and costs `V`.
- Route cost = `WL + V x vias`.

Design rules:

- **DR1**: a grid point belongs to at most one net, and other nets' pins are always off-limits.
- **DR2**: no wrong-way steps.
- **DR3**: vias of different nets on the same cut must not be neighbours, diagonals included.

## How it works

1. **Parse** (`parse.py`): strip comments, split the file into tokens, and build the grid size, via cost, the set of blocked points and the nets in file order.
2. **Search** (`router.py`, `dijkstra`): every point already in the net's tree starts at label 0, and a multi-source Dijkstra labels every reachable point with its minimum cost from the tree. Moves are checked by `is_valid` (layer direction, bounds, blocks, DR3).
3. **Traceback** (`router.py`, `traceback`): from the new pin, step to the first neighbour in the order N, E, S, W, Up, Down whose label plus move cost equals the current label, until a tree point is reached. This makes every branch unique.
4. **Multi-pin nets** (`router.py`, `Route_Net`): the tree starts as pin 1, and each later pin joins with one branch. Pins not yet connected are blocked so a branch cannot pass through them.
5. **Output** (`run.py`): each net is printed as `NET`, one `BRANCH` block per branch, `END`, then `WL n VIAS v`.

## Project layout

```
run.py        command-line entry point and output formatting
parse.py      input tokenizer and parser
router.py     move validation, Dijkstra, traceback, multi-pin routing
tests/own/    my own small test inputs
AI_USE.md     log of AI use, as required by the course
```

## Status

- [x] Core cases (single net: open, forced to M3, 4-pin tree): 3/3 passing
- [ ] Multiple nets with DR1 and DR3 between nets
- [ ] Rip-up and re-route
- [ ] `draw` SVG visualization
- [ ] Alternatives study in `experiments/`

## Reference

C. Y. Lee, "An Algorithm for Path Connections and Its Applications," _IRE Transactions on Electronic Computers_, vol. EC-10, no. 3, pp. 346-365, Sept. 1961.
