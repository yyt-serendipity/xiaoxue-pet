"""Offline whole-figure compilation for the coordinated pair. No runtime imports."""
from pathlib import Path
import hashlib
import json
import statistics
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / '.asset-build-tools'))
import cv2
import numpy as np
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QImage, QPainter

GRIDS = {'turnaround': (3, 1), 'blink-cycle': (4, 1), 'wave-cycle': (3, 2),
         'walk-cycle': (4, 2), 'drink': (2, 2), 'care': (2, 2),
         'expressions': (2, 2), 'heart-finger': (3, 2),
         'heart-chest': (3, 2), 'heart-overhead': (3, 2)}
BASE = {'turnaround', 'blink-cycle', 'wave-cycle', 'walk-cycle'}
HEIGHTS = (119, 187, 238, 306, 64)


def figures(path, columns, rows):
    data = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_UNCHANGED)
    if data is None or data.shape[2] != 4 or (data[:, :, 3] < 32).mean() < .15:
        raise ValueError(f'Expected a genuinely transparent atlas: {path}')
    height, width = data.shape[:2]
    result = []
    for row in range(rows):
        for col in range(columns):
            cell = data[round(row*height/rows):round((row+1)*height/rows),
                        round(col*width/columns):round((col+1)*width/columns)].copy()
            count, labels, stats, _ = cv2.connectedComponentsWithStats((cell[:, :, 3] > 127).astype(np.uint8))
            if count < 2:
                raise ValueError(f'Empty atlas cell: {path}, {row}, {col}')
            label = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
            if stats[label, cv2.CC_STAT_AREA] < 4000:
                raise ValueError(f'Incomplete figure: {path}, {row}, {col}')
            # Isolate a complete connected figure and its antialiased edge;
            # low-opacity background haze is not part of the sprite.
            mask = cv2.dilate((labels == label).astype(np.uint8), np.ones((3, 3), np.uint8))
            cell[:, :, 3] *= mask
            ys, xs = np.where(cell[:, :, 3] > 8)
            crop = cell[ys.min():ys.max()+1, xs.min():xs.max()+1]
            rgba = cv2.cvtColor(crop, cv2.COLOR_BGRA2RGBA)
            image = QImage(rgba.data, rgba.shape[1], rgba.shape[0], rgba.strides[0], QImage.Format_RGBA8888).copy()
            result.append(image)
    return result


def head_width(image, band=.32):
    rgba = np.frombuffer(image.bits(), np.uint8).reshape(image.height(), image.width(), 4)
    widths = []
    for row in rgba[:round(image.height()*band), :, 3]:
        x = np.flatnonzero(row > 127)
        if len(x): widths.append(int(x[-1]-x[0]+1))
    return float(np.percentile(widths, 95))


def render(image, height, scale, anchor_feet=True):
    canvas = QImage(round(height*1.05), height, QImage.Format_ARGB32_Premultiplied)
    canvas.fill(Qt.transparent)
    rgba = np.frombuffer(image.bits(), np.uint8).reshape(image.height(), image.width(), 4)
    _, xs = np.where(rgba[round(image.height()*.90):, :, 3] > 127)
    anchor = (float(xs.min())+float(xs.max()))/2 if anchor_feet and len(xs) else image.width()/2
    # Entire figures are translated/scaled; no separate body parts or warping.
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.SmoothPixmapTransform)
    painter.drawImage(QRectF(canvas.width()/2-anchor*scale,
                            height*.97-image.height()*scale,
                            image.width()*scale, image.height()*scale), image)
    painter.end()
    return canvas


def save(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not image.save(str(path)):
        raise RuntimeError(f'Cannot write sprite: {path}')


def compile_assets(directory):
    directory = Path(directory)
    profile = json.loads((directory/'paired-style.json').read_text(encoding='utf-8'))
    banks, sources = {}, {}
    for name, grid in GRIDS.items():
        path = directory/(name+'.png') if name in BASE else directory/'unified-source'/(name+'.png')
        banks[name] = figures(path, *grid)
        sources[str(path.relative_to(directory))] = hashlib.sha256(path.read_bytes()).hexdigest()
    neutral = banks['blink-cycle'][0]
    standing = float(profile['standing_height'])
    target_head = standing*head_width(neutral)/neutral.height()
    scales = {}
    for name, images in banks.items():
        if name == 'turnaround':
            factor = standing/statistics.median(im.height() for im in images)
        elif name == 'care':
            factor = target_head/head_width(images[0], .40)
        else:
            factor = target_head/head_width(images[0])
        # Leave headroom for raised hands using ONE scale per whole sequence.
        factor = min(factor, .95/max(im.height() for im in images),
                     .96/max(im.width() for im in images))
        scales[name] = factor
    prepared = directory/'prepared'
    for height in HEIGHTS:
        out = prepared/('thumbs' if height == 64 else str(height))
        frames = {name:[render(im, height, scales[name]*height, name != 'care') for im in images]
                  for name, images in banks.items()}
        for name in ('blink-cycle', 'walk-cycle', 'wave-cycle', 'drink'):
            if height != 64:
                for i, frame in enumerate(frames[name]): save(frame, out/name/f'{i}.png')
        for i, name in enumerate(('正面','侧面','背面')): save(frames['turnaround'][i], out/(name+'.png'))
        for name, frame in [('正面',frames['blink-cycle'][0]),('wave',frames['wave-cycle'][2]),
                            ('walk1',frames['walk-cycle'][0]),('walk2',frames['walk-cycle'][4]),
                            ('drink',frames['drink'][2])]: save(frame, out/(name+'.png'))
        for bank, names in [('care',('read','sit','sleep','eat')),('expressions',('shy','happy','stretch','lift'))]:
            for name, frame in zip(names,frames[bank]): save(frame,out/(name+'.png'))
        for name in ('heart_finger','heart_chest','heart_overhead'):
            images = frames[name.replace('_','-')]
            save(images[4],out/(name+'.png'))
            if name == 'heart_chest': save(images[4],out/'heart.png')
            if height != 64:
                for i, frame in enumerate(images+[images[2],images[0]]): save(frame,out/'heart-smooth'/name/f'{i}.png')
                for i,j in enumerate((1,3,4,5)): save(images[j],out/name/f'{i}.png')
    (prepared/'manifest.json').write_text(json.dumps({'version':2,'heights':[119,187,238,306],
        'paired_style':profile,'sources':sources},ensure_ascii=False,indent=2),encoding='utf-8')
    (prepared/'unified-art.json').write_text(json.dumps({'version':2,'full_figure_only':True,
        'runtime_heights':[119,187,238],'style_reference':'unified-source/style-reference.png',
        'sources':sources,'calibrated_scales':scales},indent=2),encoding='utf-8')
    from build_heart_motion import build
    from build_action_motion import build as build_actions
    build()
    build_actions()
    print('Paired full-figure compilation complete:', profile['role'], flush=True)
