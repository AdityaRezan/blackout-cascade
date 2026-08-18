# Blackout-Cascade — Cascading Failure Analysis of a Power Transmission Grid

A DC power-flow model of a 60-bus transmission grid that simulates cascading line
failures: one line trips, power reroutes by physics (not by choice), other lines
overload and trip, and the failure propagates. Includes full N-1 and sampled N-2
contingency screening and a criticality sweep showing the sharp transition between
resilient and fragile grids.

## How the## How the cascade works

1. Solve DC power flow: line flows follow from bus injections and susceptances
2. Trip any line loaded beyond capacity (capacity = alpha x base flow + margin)
3. Power instantly reroutes over remaining lines - resolve flow again
4. Repeat until no new overloads: the cascade has arrested or islanded the grid

Load served is computed per island: loads in components with no generator black out.

## Results (60 buses, 128 lines, alpha = 1.25)

| Screening | Finding |
|---|---|
| N-1 (every single line) | worst line triggers a 10-line cascade, 4.5% load shed |
| N-2 (800 random pairs) | 19 pairs cause 10+ line failures; worst pair sheds 61.6% of load |

The N-2 result is the punchline: a grid that passes N-1 screening almost everywhere
can still lose most of its load from just two simultaneous outages - which is how
real blackouts (2003 US Northeast, 2012 India) actually started.

## The criticality curve

Sweeping capacity margin alpha from 1.05 to 1.8:

| alpha | mean cascade size | max cascade |
|---|---|---|
| 1.05 | 3.12 | 79 |
| 1.15 | 1.32 | 42 |
| 1.25 | 1.08 | 10 |
| 1.80 | 1.00 | 1 |

Below alpha 1.15 the grid sits near a critical point where single failures can
consume most of the network - the same heavy-tailed blackout-size behaviour
documented in real grid data.

Plots: results/cascade_analysis.png (N-2 size distribution, blackout scatter,
criticality curve), results/cascade_map.png (worst cascade drawn on the grid map).

## How to run

```bash
pip install -r requirements.txt
python src/experiment.py
```

## Concepts used

DC power flow approximation, graph Laplacian solve, N-1/N-2 contingency analysis,
union-find islanding, load shedding computation, self-organised criticality.

