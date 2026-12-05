# OptimaLee

A three-layer Lee maze router in pure Python, built for CSCE 3304 Digital Design II (AUC, Fall 2026), Project 2, Option 4.

It routes multi-pin nets on a `W x H` grid with three metal layers, using vias, preferred wiring directions and three design rules, and rips up and re-routes when nets block each other.

**Live viewer:** [optimalee-gui.vercel.app](https://optimalee-gui.vercel.app/)

![The router at work: the wavefront spreads, the traceback lights up, and each net is committed](docs/gui-demo.gif)

*Five nets on a 16 × 12 grid with a wall that has two gaps. Each cell shows its label (cost from the tree); the amber outline is the wavefront, the dark line is the traceback, and committed nets keep their colour.*

## Results

| Case | Cost | Reference | Bound (1.15x) | Rip-ups | Run time |
|---|---|---|---|---|---|
| core: open, block, tree | exact match | | | | |
| multi.txt | 130 | 130 | 149.5 | 6 | 17 ms |
| bus.txt | 232 | 232 | 266.8 | 1 | 21 ms |

All public core, full and `draw` tests pass (`python3 grade.py maze --sub .`). Run times are wall clock on a MacBook Pro, Python 3.

![run.py draw output for bus.txt: one panel per layer](experiments/results/bus_dr3_on.svg)

*`python3 run.py draw` on bus.txt: every net in its own colour, vias drawn on both layers they join, pins as rings on M1.*

## Interactive viewer

`gui/index.html` (deployed at [optimalee-gui.vercel.app](https://optimalee-gui.vercel.app/)) runs the same algorithm as `router.py` in the browser and animates it: place pins, paint blocks on any layer, set the via cost, then step through the search. It reproduces `run.py` exactly on the public cases (bus.txt: cost 232, one rip-up; multi.txt: cost 130). It is a viewer only; the grader never runs it.

| Wavefront mid-search (bus.txt, routing N7 after its rip-up) | The three layers stacked, M1 at the bottom |
|---|---|
| ![Wavefront labels on M1, M2 and M3](docs/gui-wavefront.png) | ![3D layer stack of the routed bus case](docs/gui-layer-stack.png) |

![bus.txt fully routed in the viewer: cost 232, WL 150, 41 vias, 1 rip-up](docs/gui-bus-routed.png)

## Usage

```
python3 run.py route FILE          route every net, print routes to stdout
python3 run.py draw FILE ROUTES    draw a routes file as SVG (one panel per layer)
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

## Model and rules

- A grid point is `(x, y, l)`: x east, y north, layer 1 to 3.
- M1 and M3 run east-west, M2 runs north-south. A wire step costs 1, a via costs `V`.
- Cost = `WL + V x vias`.
- **DR1**: one net per grid point; other nets' pins are always off-limits.
- **DR2**: no wrong-way steps.
- **DR3**: vias of different nets on the same cut must be at least 2 apart in x or y.

## How it works

1. **Parse** (`parse.py`): strip comments, tokenize, build the grid, via cost, blocked points and nets.
2. **Search** (`router.py`, `dijkstra`): every point already in the net's tree starts at label 0; a multi-source Dijkstra labels every reachable point with its minimum cost. `is_valid` enforces direction, bounds, blocks and DR3.
3. **Traceback** (`traceback`): from the new pin, step to the first neighbour in the order N, E, S, W, Up, Down whose label plus move cost equals the current label. This makes every branch unique.
4. **Multi-pin nets** (`Route_Net`): the tree starts as pin 1 and each later pin joins with one branch; unconnected own pins are blocked.
5. **Many nets** (`route_all`): each net sees routed points and other nets' pins as blocked (DR1); each routed via forbids its 3 x 3 neighbourhood on that cut (DR3). When a net fails, it moves to the front of the order and everything is re-routed.
6. **Output** (`run.py`): every net printed in file order with its branches, WL and vias. `draw.py` renders the SVG.

## Project layout

```
run.py          command line and output formatting
parse.py        tokenizer and parser
router.py       move validation, Dijkstra, traceback, multi-pin and multi-net routing
draw.py         SVG visualization
experiments/    alternatives study (see experiments/README.md)
gui/            interactive viewer, deployed at optimalee-gui.vercel.app
docs/           README images and the demo GIF
slides.pdf      full deck (30 slides)
presentation.pdf  10-minute talk
AI_USE.md       log of AI use, as required by the course
```

## Alternatives study

Two alternatives in `experiments/`, run on the public cases and on generated grids from 10 to 30 points wide:

- **A\* search**: same optimal branches, 4 to 16x fewer grid points labeled.
- **Regret ordering** (from vehicle-routing heuristics): routes the most-squeezed net first; total cost 117 on multi and 221 on bus, below the reference, but mixed on generated grids.

Details, commands and results are in `experiments/README.md` and `slides.pdf`.

## References

- C. Y. Lee, "An Algorithm for Path Connections and Its Applications," *IRE Trans. Electronic Computers*, vol. EC-10, no. 3, pp. 346-365, 1961.
- P. E. Hart, N. J. Nilsson, B. Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths," *IEEE Trans. SSC*, 4(2):100-107, 1968.
- J.-Y. Potvin, J.-M. Rousseau, "A Parallel Route Building Algorithm for the Vehicle Routing and Scheduling Problem with Time Windows," *EJOR*, 66(3):331-340, 1993.

Full list in `slides.pdf`.
