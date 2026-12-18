#!/usr/bin/env python3
"""Check the ice plant photographs in H1 and P762 from local source files.

The default uses the published transform. Add --refit to estimate it again.
This optional visual check uses PyMuPDF, Pillow, NumPy and SciPy. See MEDIA.md.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
from scipy.ndimage import affine_transform, gaussian_filter
from scipy.optimize import minimize

H1 = "252f032a286cfeb883fceaed7a33fe23f1383735fd7212649b8937fa045499b2"
P762 = "a8f083dc2192147dfa66242eddf4df9f55cf783e514f02ba1f81deca9168f513"
UPPER = np.s_[92:278, 61:603]
LOWER = {"Car": np.s_[302:396, 540:622], "Platform": np.s_[319:394, 214:545]}
FIT = np.array([-4.79798012, -47.5959711, 1.25993107, 1.21433868, -.00117064360, .00615653273])


def inputs(pdf, front):
    for path, expected in ((pdf, H1), (front, P762)):
        if sha256(path.read_bytes()).hexdigest() != expected:
            print(f"Different file hash for {path.name}. Verify the source before comparing results.")
    with fitz.open(pdf) as doc:
        page = doc[101]
        zoom = 852 / page.rect.width
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), colorspace=fitz.csGRAY)
        view = np.asarray(Image.frombytes("L", (pix.width, pix.height), pix.samples), dtype=float)
    with Image.open(front) as src:
        if view.shape != (629, 852) or src.size != (5851, 7552):
            raise ValueError("Source dimensions differ. Check MEDIA.md for the original files.")
        box = tuple(int(x * n) for x, n in zip((.505, .472, .864, .695), src.size * 2))
        paper = np.asarray(src.crop(box).convert("L").resize((811, 650), Image.Resampling.LANCZOS), dtype=float)
    return view, paper


def contrast(img, small, large):
    low = gaussian_filter(img, small)
    return low - gaussian_filter(low, large)


def standardize(x):
    return (x - x.mean()) / max(.01, x.std())


def agreement(region, view, paper, params):
    tx, ty, sx, sy, a, b = params
    matrix = [[sy, b], [a, sx]]
    offset = np.add([ty, tx], np.dot(matrix, [s.start for s in region]))
    crop = view[region]
    patch = affine_transform(paper, matrix, offset, output_shape=crop.shape, order=1, cval=255)
    return (standardize(crop) * standardize(patch)).mean()


def estimate(view, paper):
    params = np.array([-8., -37., 1.264, 1.228, .004, -.01])
    scale = np.array([250., 250., 1., 1., 1., 1.])
    for radius in (6, 4, 2, 1.6):
        left, right = [contrast(im, radius, 3 * radius) for im in (view, paper)]
        def loss(p):
            return -agreement(UPPER, left, right, p * scale)
        result = minimize(loss, params / scale, method="L-BFGS-B", options={"maxiter": 58})
        params = result.x * scale
        print(f"Scale {radius}, upper region agreement {-result.fun:.4f}, {result.message}")
    return params


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("h1", type=Path)
    parser.add_argument("p762", type=Path)
    parser.add_argument("--refit", action="store_true")
    args = parser.parse_args()
    view, paper = inputs(args.h1, args.p762)
    params = estimate(view, paper) if args.refit else FIT
    print("Transform", params)
    left, right = [contrast(im, 3, 13) for im in (view, paper)]
    print("Area        matched     x-12     x+12     y-12     y+12")
    for title, region in LOWER.items():
        values = [agreement(region, left, right, params + [dx, dy, 0, 0, 0, 0])
                  for dx, dy in ((0, 0), (-12, 0), (12, 0), (0, -12), (0, 12))]
        print(f"{title:10s}" + "".join(f"{v:9.4f}" for v in values))


if __name__ == "__main__":
    main()
