import numpy as np


class PowerGrid:
    def __init__(self, n_buses=60, seed=4, alpha=1.25):
        self.rng = np.random.default_rng(seed)
        self.n = n_buses
        self.alpha = alpha
        self._build_topology()
        self._assign_power()
        self.base_flows = self.dc_power_flow(frozenset())
        self.capacity = self.alpha * np.abs(self.base_flows) + 8.0

    def _build_topology(self):
        pos = self.rng.uniform(0, 100, (self.n, 2))
        self.pos = pos
        edges = set()
        for i in range(self.n):
            d = np.hypot(pos[:, 0] - pos[i, 0], pos[:, 1] - pos[i, 1])
            d[i] = 1e9
            for j in np.argsort(d)[:3]:
                edges.add((min(i, int(j)), max(i, int(j))))
        added = 0
        while added < self.n // 5:
            a, b = (int(x) for x in self.rng.integers(0, self.n, 2))
            e = (min(a, b), max(a, b))
            if a != b and e not in edges:
                edges.add(e)
                added += 1
        self.edges = sorted(edges)
        self.m = len(self.edges)
        self.susceptance = self.rng.uniform(0.5, 2.0, self.m)

    def _assign_power(self):
        n_gen = max(self.n // 5, 3)
        gens = self.rng.choice(self.n, n_gen, replace=False)
        self.injection = np.zeros(self.n)
        loads = np.setdiff1d(np.arange(self.n), gens)
        amt = self.rng.uniform(5, 15, len(loads))
        self.injection[loads] = -amt
        self.injection[gens] = amt.sum() / n_gen
        self.gens = set(int(g) for g in gens)

    def dc_power_flow(self, failed):
        B = np.zeros((self.n, self.n))
        for k, (i, j) in enumerate(self.edges):
            if k in failed:
                continue
            b = self.susceptance[k]
            B[i, i] += b
            B[j, j] += b
            B[i, j] -= b
            B[j, i] -= b
        theta = np.zeros(self.n)
        Br = B[1:, 1:] + 1e-9 * np.eye(self.n - 1)
        theta[1:] = np.linalg.solve(Br, self.injection[1:])
        flows = np.zeros(self.m)
        for k, (i, j) in enumerate(self.edges):
            if k in failed:
                continue
            flows[k] = self.susceptance[k] * (theta[i] - theta[j])
        return flows

