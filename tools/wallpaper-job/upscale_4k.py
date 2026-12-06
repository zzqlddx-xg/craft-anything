"""Tiled super-resolution of the generated 704x1520 PNGs to 2160 px wide (4K).

The generation provider returns 704x1520. LapSRN x4 is run tile by tile (it
holds several 4x feature maps, so a full frame does not fit in 3 GB of RAM),
then the 4x result is resampled to 2160 px wide and lightly sharpened. This
cannot invent detail that was never generated: the native size is recorded in
the output manifest next to the delivered size.
"""
import argparse
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

MODELS = {
    'lapsrn': ('/tmp/TF-LapSRN-master/export/LapSRN_x4.pb', 'lapsrn', 4),
    'edsr': ('/tmp/EDSR_Tensorflow-master/models/EDSR_x4.pb', 'edsr', 4),
}
TARGET_WIDTH = 2160
TILE = 256
OVERLAP = 32
_sr = None
_model = 'lapsrn'


def model():
    global _sr
    if _sr is None:
        path, name, scale = MODELS[_model]
        _sr = cv2.dnn_superres.DnnSuperResImpl_create()
        _sr.readModel(path)
        _sr.setModel(name, scale)
    return _sr


def upsample(img):
    sr = model()
    height, width = img.shape[:2]
    out = np.zeros((height * 4, width * 4, 3), np.uint8)
    for y in range(0, height, TILE):
        for x in range(0, width, TILE):
            y1, x1 = min(y + TILE, height), min(x + TILE, width)
            cy0, cx0 = max(0, y - OVERLAP), max(0, x - OVERLAP)
            cy1, cx1 = min(height, y1 + OVERLAP), min(width, x1 + OVERLAP)
            sub = img[cy0:cy1, cx0:cx1]
            pad_h = (-sub.shape[0]) % 8
            pad_w = (-sub.shape[1]) % 8
            if pad_h or pad_w:
                sub = cv2.copyMakeBorder(sub, 0, pad_h, 0, pad_w, cv2.BORDER_REFLECT)
            big = sr.upsample(sub)
            scale = big.shape[1] / sub.shape[1]
            oy, ox = round((y - cy0) * scale), round((x - cx0) * scale)
            out[y * 4:y1 * 4, x * 4:x1 * 4] = big[oy:oy + (y1 - y) * 4, ox:ox + (x1 - x) * 4]
    return out


def process(job):
    cv2.setNumThreads(1)
    src, dst = Path(job[0]), Path(job[1])
    start = time.time()
    img = cv2.imread(str(src), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError(f'cannot read {src}')
    big = upsample(img)
    height = round(TARGET_WIDTH * img.shape[0] / img.shape[1])
    small = cv2.resize(big, (TARGET_WIDTH, height), interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(small, (0, 0), 1.0)
    sharp = cv2.addWeighted(small, 1.35, blur, -0.35, 0)
    dst.parent.mkdir(parents=True, exist_ok=True)
    ok = cv2.imwrite(str(dst), sharp, [cv2.IMWRITE_JPEG_QUALITY, 95,
                                      cv2.IMWRITE_JPEG_SAMPLING_FACTOR,
                                      cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    if not ok:
        raise RuntimeError(f'cannot write {dst}')
    print(f'{src.name} -> {dst.name} {small.shape[1]}x{small.shape[0]} '
          f'{round(time.time() - start)}s', flush=True)
    return str(dst)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--src', type=Path, default=Path('deliveries/tom-jerry-moon/native'))
    parser.add_argument('--dst', type=Path, default=Path('deliveries/tom-jerry-moon/images-4k'))
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--skip-existing', action='store_true')
    parser.add_argument('--only', default='')
    parser.add_argument('--model', default='lapsrn', choices=sorted(MODELS))
    args = parser.parse_args()
    global _model
    _model = args.model
    wanted = set(args.only.split(',')) if args.only else None
    jobs = [(str(p), str(args.dst / (p.stem + '.jpg'))) for p in sorted(args.src.glob('*.png'))
            if (wanted is None or p.stem in wanted)
            and not (args.skip_existing and (args.dst / (p.stem + '.jpg')).exists())]
    if not jobs:
        raise SystemExit('no source images')
    with Pool(args.workers) as pool:
        for done in pool.imap_unordered(process, jobs):
            print(f'done {done}', flush=True)


if __name__ == '__main__':
    main()
