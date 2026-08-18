# About Blackout-Cascade

## What this project is

Power does not flow where operators want - it flows where physics sends it, by
Kirchhoff's laws. When a transmission line fails, its power instantly redistributes
over every remaining path, and lines that were comfortably loaded can jump past
their limits and trip too. That chain reaction is a cascading blackout, and it is
how a single sagging line in Ohio blacked out 55 million people in 2003.

This project builds the standard research model of that process and uses it to
answer: how close to the edge does a grid have to run before small failures become
catastrophes?

## The physics model

DC power flow - the standard linearisation for transmission studies. Line flow is
proportional to the phase-angle difference across it times its susceptance. Bus
angles come from solving B theta = P where B is the network susceptance Laplacian
and P is the injection vector (generators positive, loads negative). One bus is the
angle reference. After removing failed lines, B changes and the solve repeats - the
rerouting is automatic physics, no routing decisions involved.

Islanding: when failures split the graph, union-find identifies components; any
island without a generator sheds all its load. Load served is the fraction still
connected to generation.

## What each file does

grid.py builds a synthetic 60-bus grid (3-nearest-neighbour geometric graph plus
random long lines - matching real grid topology statistics), assigns generators
and loads, and solves DC power flow. Line capacity is alpha times the base flow
plus a floor, the standard Motter-Lai capacity model.

cascade.py runs the failure loop: trip overloaded lines, re-solve, repeat until
stable. cascade_size computes the fraction of load still served after islanding.

experiment.py runs three studies: N-1 (every single-line outage), N-2 (800 random
pairs), and the alpha criticality sweep. Renders the cascade map and statistics.

## Results and what they mean

N-1 vs N-2 is the core lesson. This grid passes N-1 screening comfortably - only
one line of 128 triggers any cascade, worst case sheds 4.5% of load. But N-2
screening finds pairs that shed 61.6%. Real interconnections are N-1 secure by
regulation; major blackouts almost always begin with two or more overlapping
events, exactly what N-1 cannot see.

The alpha sweep shows a sharp transition near alpha 1.15: above it cascades stay
local, below it single failures can consume most of the grid. Operating margin is
not a luxury - it is the distance from a phase transition.

## Questions this project can answer

1. Why DC power flow instead of full AC?
   For high-voltage transmission, angle differences are small and voltage
   magnitudes near nominal, so the linear approximation is accurate within a few
   percent for flow studies - and it turns each cascade round into one linear
   solve instead of an iterative AC solution that may not converge mid-collapse.

2. Why does N-1 security not prevent blackouts?
   N-1 guarantees survival of any single outage. Cascades that matter start from
   two or more overlapping events (fault plus misoperation, two lines in a storm)
   - the N-2 space is quadratically larger and not required by standards.

3. What does the alpha sweep say about grid economics?
   Capacity margin is expensive idle infrastructure. The sweep quantifies the
   trade: below a critical margin, expected blackout size diverges. The knee of
   the curve is the rational operating point.

