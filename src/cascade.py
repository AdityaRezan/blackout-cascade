import numpy as np

from grid import PowerGrid


def cascade(g, initial_failures, max_rounds=50):
    failed = set(initial_failures)
    history = [set(initial_failures)]
    for _ in range(max_rounds):
        flows = g.dc_power_flow(frozenset(failed))
        newly = set()
        for k in range(g.m):
            if k in failed:
                continue
            if abs(flows[k]) > g.capacity[k]:
                newly.add(k)
        if not newly:
            break
        failed |= newly
        history.append(newly)
    return failed, history


def cascade_size(g, failed):
    flows = g.dc_power_flow(frozenset(failed))
    served = 0.0
    total = -g.injection[g.injection < 0].sum()
    comp = connected_components(g, failed)
    gen_comps = {comp[b] for b in g.gens}
    for b in range(g.n):
        if g.injection[b] < 0 and comp[b] in gen_comps:
            served += -g.injection[b]
    return served / total


def connected_components(g, failed):
    parent = list(range(g.n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for k, (i, j) in enumerate(g.edges):
        if k in failed:
            continue
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
    return [find(b) for b in range(g.n)]
