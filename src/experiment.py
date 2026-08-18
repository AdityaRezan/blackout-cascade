import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from grid import PowerGrid
from cascade import cascade, cascade_size

RESULTS = os.path.join(os.path.dirname(__file__), "..", "results")


def n_minus_1(g):
    rows = []
    for k in range(g.m):
        failed, hist = cascade(g, [k])
        rows.append((k, len(failed), len(hist), cascade_size(g, failed)))
    return rows


def n_minus_2(g, samples=800, seed=9):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(samples):
        a, b = rng.choice(g.m, 2, replace=False)
        failed, hist = cascade(g, [int(a), int(b)])
        rows.append((int(a), int(b), len(failed), len(hist),
                     cascade_size(g, failed)))
    return rows


def alpha_sweep(alphas, seed=4):
    out = []
    for al in alphas:
        g = PowerGrid(alpha=al, seed=seed)
        sizes = [len(cascade(g, [k])[0]) for k in range(g.m)]
        out.append((al, float(np.mean(sizes)), int(np.max(sizes))))
    return out


def main():
    os.makedirs(RESULTS, exist_ok=True)
    g = PowerGrid()
    print("=" * 70)
    print(f"Blackout cascade - {g.n} buses, {g.m} lines, alpha {g.alpha}")
    print("=" * 70)

    r1 = n_minus_1(g)
    sizes1 = np.array([r[1] for r in r1])
    served1 = np.array([r[3] for r in r1])
    worst = r1[int(np.argmax(sizes1))]
    print(f"N-1: worst single line {worst[0]} -> {worst[1]} lines lost, "
          f"{100 * (1 - worst[3]):.1f}% load shed")
    print(f"N-1: {np.sum(sizes1 > 1)} of {g.m} lines trigger any cascade")

    r2 = n_minus_2(g)
    sizes2 = np.array([r[2] for r in r2])
    served2 = np.array([r[4] for r in r2])
    big = np.sum(sizes2 >= 10)
    print(f"N-2: {big} of {len(r2)} pairs cause >=10 line failures")
    print(f"N-2: worst pair sheds {100 * (1 - served2.min()):.1f}% of load")

    al_rows = alpha_sweep([1.05, 1.1, 1.15, 1.2, 1.3, 1.4, 1.6, 1.8])
    print("alpha sweep (capacity margin vs mean cascade size):")
    for al, mean_s, max_s in al_rows:
        print(f"  alpha {al:.2f}: mean {mean_s:5.2f}  max {max_s}")

    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    ax = axes[0]
    ax.hist(sizes2, bins=30, color="tab:red", alpha=0.8)
    ax.set_yscale("log")
    ax.set_xlabel("total lines failed")
    ax.set_title("N-2 cascade size distribution (log)")
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.scatter(sizes2, 100 * (1 - served2), s=12, alpha=0.5, color="tab:red")
    ax.set_xlabel("lines failed")
    ax.set_ylabel("% load shed")
    ax.set_title("Cascade size vs blackout size")
    ax.grid(alpha=0.3)

    ax = axes[2]
    als = [r[0] for r in al_rows]
    ax.plot(als, [r[1] for r in al_rows], "o-", label="mean cascade")
    ax.plot(als, [r[2] for r in al_rows], "s--", label="max cascade")
    ax.set_xlabel("capacity margin alpha")
    ax.set_title("Criticality: margin vs cascade size")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "cascade_analysis.png"), dpi=130)
    print("saved results/cascade_analysis.png")

    fig, ax = plt.subplots(figsize=(10, 8))
    fk, _ = cascade(g, [int(np.argmax(sizes1))])
    for k, (i, j) in enumerate(g.edges):
        xi, yi = g.pos[i]
        xj, yj = g.pos[j]
        if k == worst[0]:
            c, lw = "black", 3.0
        elif k in fk:
            c, lw = "red", 1.8
        else:
            c, lw = "lightgray", 0.8
        ax.plot([xi, xj], [yi, yj], color=c, lw=lw)
    gens = list(g.gens)
    loads = [b for b in range(g.n) if b not in g.gens]
    ax.scatter(g.pos[loads, 0], g.pos[loads, 1], s=25, c="steelblue",
               label="load bus", zorder=3)
    ax.scatter(g.pos[gens, 0], g.pos[gens, 1], s=90, marker="^", c="green",
               label="generator", zorder=3)
    ax.set_title("Worst N-1 cascade: black = trigger line, red = cascaded failures")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "cascade_map.png"), dpi=130)
    print("saved results/cascade_map.png")

    np.save(os.path.join(RESULTS, "n2_results.npy"), np.array(r2))


if __name__ == "__main__":
    main()
