# Experiments

Alternatives study for OptimaLee. Everything here imports the main router
(`router.py`, `parse.py` in the repo root), so the baseline numbers come from the
same code that `run.py` uses. Run every command from the repo root.

## Files

| File | What it is |
|---|---|
| `common.py` | Shared helpers: loading a case, total cost, routing nets in a given order with DR1/DR3 between nets, move-to-front rip-up, and the baseline Lee net router instrumented to count labeled points |
| `gen.py` | Random input generator in the course file format |
| `astar.py` | Alternative 1: A* search vs Lee's full Dijkstra wavefront |
| `regret.py` | Alternative 2: regret-based dynamic net ordering vs move-to-front |

## 1. Generate larger inputs

```
python3 experiments/gen.py experiments/cases --sizes 10 15 20 25 30 --seeds 2
```

Writes `gen_NN_sK.txt`: an N x 0.75N grid, a few random blocks, about N/2 nets of
2 to 4 pins. Seeds are fixed, so the same files come out every time. Not every
generated case is routable (a pin can end up walled in); a FAIL is reported as such.

## 2. Alternative 1: A* vs Lee

```
python3 experiments/astar.py tests/maze/visible/multi.txt tests/maze/visible/bus.txt experiments/cases/*.txt
```

Both methods use the same move-to-front rip-up loop and the same DR1/DR3 rules;
only the single-branch search differs.

- **Lee (baseline)**: full Dijkstra from the tree, labels every reachable point,
  then traces back.
- **A\***: same multi-source start, heap ordered by `g + h`, stops when the target
  is popped. `h = |dx| + |dy| + VIA_COST * v`, where `v = 2` on M1 when `dy != 0`
  (must climb to M2 and come back) and `|l - 1|` otherwise. `h` never overestimates,
  so every branch is still minimum cost.

Columns: total cost, WL, vias, rip-ups, `labeled` = grid points that received a
label summed over every branch searched (report item 4), and run time in ms.

Note: A* traces back through parent pointers, not the N, E, S, W, Up, Down rule, so
when two branches tie in cost it can pick a different one. That changes what later
nets see, so the total cost can differ from Lee's even though each branch is optimal.

## 3. Alternative 2: regret ordering vs move-to-front

```
python3 experiments/regret.py tests/maze/visible/multi.txt tests/maze/visible/bus.txt experiments/cases/*.txt
```

- **Move-to-front (baseline, run.py)**: file order; when a net fails, move it to
  the front and start again.
- **Regret**: route each net alone to get its solo cost. Then, at every step,
  re-route every unrouted net against what is already placed and pick the one
  whose cost has grown the most over its solo cost (infinity if it can no longer
  route). If even that net fails, fall back to move-to-front starting from the
  regret order. Idea borrowed from regret heuristics in vehicle routing.

Columns: total cost, WL, vias, rip-ups, run time, and the net order that succeeded.
