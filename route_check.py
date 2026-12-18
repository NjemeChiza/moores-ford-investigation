#!/usr/bin/env python3
"""Recompute the two-route comparison for study B53. No downloads or dependencies.

W39 uses the 1939 Walton County base. O38 uses the 1938 Oconee base.
Both are on the later federal census images. See ROUTES.md for assumptions.
"""
from pathlib import Path
import csv
import math

ROOT = Path(__file__).resolve().parent
ALTERNATIVES = ('school', 'east', 'track', 'past', 'creek')


def read_points():
    lines, scales = {}, {}
    with (ROOT / 'data' / 'route-points.tsv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            name = row['line']
            scale = int(row['pixels_per_mile'])
            coords = lines.setdefault(name, [])
            if int(row['point']) != len(coords) + 1 or scales.setdefault(name, scale) != scale:
                raise ValueError('Discontinuous point list for ' + name)
            if {'W39': 466, 'O38': 600}[row['map']] != scale:
                raise ValueError('Scale for ' + name)
            coords.append((float(row['x_right']), float(row['y_down'])))
    return lines, scales


def distance(coords):
    return sum(math.dist(a, b) for a, b in zip(coords, coords[1:]))


def from_ford(coords, pixels):
    for a, b in zip(coords[::-1], coords[-2::-1]):
        span = math.dist(a, b)
        if pixels <= span:
            return tuple(x + (y - x) * pixels / span for x, y in zip(a, b))
        pixels -= span
    raise ValueError('Destination falls outside the road')


def calculation():
    lines, scales = read_points()
    legs = {k: distance(v) / scales[k] for k, v in lines.items()}
    paved = legs['highway west'] + legs['highway east']
    dirt = legs['ford']
    print('Walton turn to stop or ford (mi)  {:.3f}'.format(dirt))
    print('Walton turn to Oconee turn (mi)   {:.3f}'.format(paved))
    print('Via upper Walton approach (mi)    {:.3f}'.format(legs['school approach'] + legs['shared finish']))
    if lines['highway west'][0] != lines['ford'][0] or lines['shared finish'][-1] != lines['ford'][-1]:
        raise ValueError('Walton endpoints')
    print('Oconee route    From ford   Via ford   Via mill    Gap   Mill floor*   Tie at')
    for name in ALTERNATIVES:
        if lines[name][0] != lines['highway east'][-1] or lines[name][-1] != lines['school'][-1]:
            raise ValueError('Oconee endpoints')
        for x in (1.8, 1.5):
            v = dirt + x
            m = paved + legs[name] - x
            point = from_ford(lines[name], x * scales[name])
            floor = paved + math.dist(lines[name][0], point) / scales[name]
            tie = (paved + legs[name] - dirt) / 2
            print(f'{name:14s} {x:8.1f} {v:10.2f} {m:10.2f} {m-v:6.2f} {floor:12.2f} {tie:8.2f}')
            if not floor > v or not .95 * (paved + legs[name]) - x - .2 > 1.05 * dirt + x + .2:
                raise ValueError('Check result and descriptions for ' + name)
    print('* Highway to the modeled Oconee turn, then a straight line. All distances in miles.')
    print('Minutes, school model only (no waits or changes in local speed)')
    print('Road mph   Highway mph    Ford home  Mill home   Ford Williams   Mill Williams')
    for local, highway in ((18, 50), (20, 40), (25, 50), (30, 50)):
        row = []
        for x in (1.8, 1.5):
            row.extend(((dirt + x) * 60 / local, 60 * (paved / highway + (legs['school'] - x) / local)))
        print(f'{local:6d} {highway:11d}' + ''.join(f'{v:13.2f}' for v in row))


if __name__ == '__main__':
    calculation()
