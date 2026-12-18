#!/usr/bin/env python3
"""Reproduce historical driving tests for study B71, using the Python standard library.

Run from any directory. Map length checks and timed legs are separate tests.
Read DRIVE.md for the assumptions, particularly the direction of each drive.
"""
import argparse
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEGS = (
    ('Direct from Monroe', 14, False),
    ('Monroe via Levy, paved turn', 8.25 + 11, True),
    ('Monroe via Levy and Powell', 8.25 + 0.5 * 60 / 35 + 11, True),
    ('Monroe via Bob, back through Levy', 10 + 1.75 + 11, True),
    ('Start at Levy’s store', 11, True),
    ('Start at Bob’s home via Levy', 1.75 + 11, True),
)
NAMES = ('Monroe to Levy', 'Good Hope to pavement', 'Pavement to Levy',
         'Levy to Powell', 'Powell via right turn', 'Powell via other turn',
         'Good Hope to ford A', 'Good Hope to ford B', 'Monroe to ford upper',
         'Monroe to ford lower')


def check_map():
    lines = {}
    with (ROOT / 'data' / 'drive-points.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            name = r['line']
            pts = lines.setdefault(name, [])
            if (r['map'] != 'W39' or int(r['pixels_per_mile']) != 466 or
                    int(r['point']) != len(pts) + 1):
                raise ValueError('Check map, scale or order at ' + name)
            pts.append((float(r['x_right']), float(r['y_down'])))
    if tuple(lines) != NAMES:
        raise ValueError('Unexpected or missing traces')
    a, b, c, d, e, f, g, h, i, j = lines.values()
    for pts in [(a[-1], c[-1], d[0]), (b[-1], c[0]), (d[-1], e[0], f[0]),
                (e[-1], f[-1], b[0], g[0], h[0]), (a[0], i[0], j[0]),
                (g[-1], h[-1], i[-1], j[-1])]:
        if len(set(pts)) != 1:
            raise ValueError('Nonmatching endpoints')
    return {key: sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) / 466
            for key, pts in lines.items()}


def travel(final_leg=15):
    return [(name, first + (final_leg if rural else 0)) for name, first, rural in LEGS]


def show_time(value):
    # Round the displayed time only. Delta in the table uses the original value.
    h, m = divmod(math.floor(value + 0.5), 60)
    return f'{h}:{m:02d}'


def clock(t):
    try:
        h, m = [int(bit) for bit in t.split(':')]
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError('Use h:mm on the afternoon clock')
    if not (1 <= h <= 10 and 0 <= m < 60):
        raise argparse.ArgumentTypeError('Choose 1:00 through 10:59 p.m.')
    return 60 * h + m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=clock, default='5:30', help='assumed start or news time, p.m.')
    parser.add_argument('--stop', type=int, default=0, choices=range(61), metavar='0–60',
                        help='total extra minutes before, during or at the end of a modeled trip')
    parser.add_argument('--target', type=clock, default='5:54', help='assumed arrival of Harrison’s car, p.m.')
    parser.add_argument('--last', choices=(15, 9), type=int, default=15,
                        help='Good Hope to ford in minutes, narrative or printed clock difference')
    args = parser.parse_args()
    if args.target > 720 or args.start + args.stop + 38 >= 720:
        parser.error('Keep this afternoon model before 12 midnight')
    print('1939 county base at 466 pixels per mile. Junctions are approximate.')
    traces = check_map()
    for label, miles in traces.items():
        print(f'{label:38s} {miles:5.2f} mi')
    a, b, c, d, e, f, g, h, i, j = traces.values()
    print('Countertests using the map only. First and second groups at 50 and 35 mph.')
    tests = [('Levy and Powell, right turn', a, d + e + g),
             ('Levy and Powell, alternate', a, d + f + g),
             ('Turn early, skip both stops', a - c, b + g)]
    for name, first, other in tests:
        time = 60 * (first / 50 + other / 35)
        faster = 60 * (first / 55 + other / 45)
        speed = other * 60 / (24 - first * 60 / 50)
        print(f'{name:30s} {first+other:5.2f} mi   {time:5.2f} min   {faster:5.2f} at 55/45')
        print(f'    After a first leg at 50, the remainder would need {speed:5.2f} mph for a fixed 24 minutes.')
    print('The following timed routes use the reported trips instead of the map lengths.')
    print('Afternoon clock. Positive margin means early. Times displayed to nearest minute.')
    print(f'Start {show_time(args.start)}, target {show_time(args.target)}, extra {args.stop} min, final leg {args.last} min')
    for name, elapsed in travel(args.last):
        arrival = args.start + elapsed + args.stop
        print(f'{name:38s} {elapsed:5.2f} min   {show_time(arrival):>5s}   {args.target-arrival:+6.2f} min')
    print('These are separate hypotheses. No person, communication or trip is established by the arithmetic.')


if __name__ == '__main__':
    main()
