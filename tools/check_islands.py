"""Check that printed parts have no floating regions in their exported (print)
orientation, i.e. no layer region with nothing under it. This is what Bambu
Studio warns about as "object has floating regions".

    python tools/check_islands.py            # every STL in /stl
    python tools/check_islands.py car tube   # just these

Voxelizes each STL (0.2 mm, layer by layer) and flags any connected region of
a layer that touches nothing in the layer below. Overhangs (connected but
sloping) are fine and not reported.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_plates import STL, read_stl  # noqa: E402

RES = 0.2  # mm, XY and layer height


def voxelize(tri: np.ndarray, res: float = RES) -> np.ndarray:
    """Solid occupancy grid (x, y, z) by vertical ray parity at cell centres."""
    tri = tri - tri.reshape(-1, 3).min(0)
    hi = tri.reshape(-1, 3).max(0)
    xs, ys, zs = (np.arange(res / 2, hi[i], res) for i in range(3))
    nx, ny = len(xs), len(ys)
    hits: dict[int, list[float]] = {}
    for A, B, C in tri:
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12:
            continue  # vertical facet
        lo = np.clip(np.floor((np.minimum(np.minimum(A, B), C)[:2] - res / 2) / res), 0, [nx - 1, ny - 1]).astype(int)
        up = np.clip(np.ceil((np.maximum(np.maximum(A, B), C)[:2] - res / 2) / res), 0, [nx - 1, ny - 1]).astype(int)
        ii, jj = np.meshgrid(np.arange(lo[0], up[0] + 1), np.arange(lo[1], up[1] + 1), indexing="ij")
        ii, jj = ii.ravel(), jj.ravel()
        px, py = xs[ii], ys[jj]
        l1 = ((B[1] - C[1]) * (px - C[0]) + (C[0] - B[0]) * (py - C[1])) / d
        l2 = ((C[1] - A[1]) * (px - C[0]) + (A[0] - C[0]) * (py - C[1])) / d
        l3 = 1 - l1 - l2
        m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        z = l1 * A[2] + l2 * B[2] + l3 * C[2]
        for i, j, zz in zip(ii[m], jj[m], z[m]):
            hits.setdefault(i * ny + j, []).append(zz)
    vox = np.zeros((nx, ny, len(zs)), bool)
    for k, h in hits.items():
        h = np.unique(np.round(h, 5))  # a ray through a shared edge hits twice
        i, j = divmod(k, ny)
        for s, e in zip(h[0::2], h[1::2]):
            vox[i, j, (zs > s) & (zs < e)] = True
    return vox


def islands(vox: np.ndarray, res: float = RES) -> list[tuple[float, float]]:
    """(z, area mm2) of every layer region with nothing directly below it."""
    out = []
    for k in range(1, vox.shape[2]):
        lab, n = ndimage.label(vox[:, :, k])
        if not n:
            continue
        below = ndimage.binary_dilation(vox[:, :, k - 1])
        touched = set(np.unique(lab[below & (lab > 0)]))
        for r in range(1, n + 1):
            if r not in touched:
                out.append(((k + 0.5) * res, float((lab == r).sum()) * res * res))
    return out


def main() -> int:
    names = sys.argv[1:] or sorted(p.stem for p in STL.glob("*.stl"))
    bad = 0
    for name in names:
        found = [(z, a) for z, a in islands(voxelize(read_stl(STL / f"{name}.stl"))) if a > 1.0]
        if found:
            bad += 1
            where = ", ".join(f"z={z:.1f} mm ({a:.0f} mm2)" for z, a in found[:5])
            print(f"FLOATING  {name}: {where}")
        else:
            print(f"ok        {name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
