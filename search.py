#!/usr/bin/env python3
"""Small, offline queries over Moore’s Ford research notes. No network access."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
FILES = sorted(p.stem for p in DATA.glob('*.jsonl'))


def fold(value):
    clean = unicodedata.normalize('NFKD', value).casefold()
    return ' '.join(re.findall(r"[a-z0-9]+", clean.replace("’", "").replace("'", "")))


def table(stem):
    with (DATA / (stem + '.tsv')).open(encoding='utf-8', newline='') as inp:
        return list(csv.DictReader(inp, delimiter='\t'))


def notes(names=FILES):
    for name in names:
        with (DATA / (name + '.jsonl')).open(encoding='utf-8') as source:
            for line in source:
                yield name, json.loads(line)


def has_page(row, page):
    key = page.upper()
    if key.startswith('M:'):
        return any(label.upper() == key for label, url in row.get('links', []))
    return key in {v.upper() for v in row.get('pages', [])}


def evidence_filter(p, opt):
    selected = None
    index_row = None
    if opt.tag:
        if opt.file not in (None, 'release') or opt.study:
            p.error('--tag applies to the release table only.')
        opt.file = 'release'
        selected = {x['id'] for x in table('release')
                    if fold(opt.tag) in {fold(v) for v in x['content'].split()}}
    if opt.case and not opt.specimen:
        p.error('Use --case with --specimen.')
    if opt.specimen or opt.status or opt.group:
        if opt.file not in (None, 'physical') or opt.study:
            p.error('Specimen, status and group filters apply to physical evidence only.')
        opt.file = 'physical'
        selected = {x['id'] for x in table('physical')
                    if not opt.status or fold(x['status']) == fold(opt.status)}
    if opt.specimen:
        case = opt.case or '44-1421'
        key = opt.specimen.upper()
        index_row = next((r for r in table('specimens') if r['position'] == key and r['case'] == case), None)
        if not index_row:
            p.error('No such position in ' + case + '.')
        print(case, key, '•', index_row['description'], '•', index_row['reading'], file=sys.stderr)
        selected &= set(index_row['rows'].split())
    if opt.group:
        key = opt.group.upper()
        index_row = next((r for r in table('laboratory') if r['id'] == key), None)
        if not index_row:
            p.error('Use a laboratory group code such as D25.')
        print(key, index_row['subject'], '•', index_row['answer'], '•', index_row['seek'], file=sys.stderr)
        selected &= set(index_row['rows'].split())
    return selected, index_row


def terms_match(text, terms):
    text = fold(text)
    return all(q in text for q in terms)


def show(note, mode, archive, links):
    if mode == 'json':
        print(json.dumps(note, ensure_ascii=False))
        return
    print('{}  {}  |  {}'.format(note['id'], note['topic'], note['heading']))
    if mode != 'titles':
        for field in ['context', 'detail', 'limits']:
            if note.get(field):
                print(('Limit or check • ' if field == 'limits' else '') + note[field])
        if note.get('pages'):
            print('PDF pages •', ' '.join(note['pages']))
        if note.get('related'):
            print('Related •', ' '.join(note['related']))
    if links:
        for ref in note.get('pages', []):
            file_id, page = ref.split(':')
            print(ref, archive[file_id]['u'] + '#page=' + page)
        for label, link in note.get('links', []):
            print(label, link)
    if mode != 'titles':
        print()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('terms', nargs='*', help='All terms must match. Quote a phrase to keep it together.')
    p.add_argument('--id', action='append', default=[], help='Exact entry ID, e.g. L1736 or K032. Repeat for more.')
    p.add_argument('--page', help='Exact source page in a note, e.g. C1:25 or E12:39')
    p.add_argument('--study', help='Study code, e.g. B52')
    p.add_argument('--checks', action='store_true', help='Find prior checks and the evidence that would reopen them.')
    p.add_argument('--file', choices=FILES, help='Restrict results to one data file.')
    p.add_argument('--tag', help='Exact release table content tag, e.g. Five. Selects the release table.')
    via = p.add_mutually_exclusive_group()
    via.add_argument('--specimen', help='One specimen position, e.g. Q18. Defaults to case 44-1421.')
    via.add_argument('--group', help='One laboratory research group, e.g. D25.')
    p.add_argument('--case', choices=['44-1421', '44-1487'], help='Case number for --specimen.')
    p.add_argument('--status', help='Exact physical evidence category, e.g. Gap or "Common source".')
    p.add_argument('--topic', help='Match part of a topic name.')
    p.add_argument('--limit', type=int, default=5, help='Maximum results. Defaults to 5.')
    p.add_argument('--offset', type=int, default=0, help='Skip a number of results.')
    p.add_argument('--format', choices=['text', 'titles', 'json'], default='text')
    p.add_argument('--links', action='store_true', help='Include all source URLs in text or title output.')
    opt = p.parse_args()
    if opt.limit < 1 or opt.offset < 0:
        p.error('Set a positive limit and a nonnegative offset.')
    selected, via_entry = evidence_filter(p, opt)
    if opt.checks and (opt.id or opt.file or opt.topic or opt.page):
        p.error('For --checks use terms, --study, --limit, --offset or --format.')
    if opt.study and not re.fullmatch(r'B\d{2,3}', opt.study, re.I):
        p.error('Use a code such as B52. For one page, use --id B52-13.')
    if opt.page and not re.fullmatch(r'[A-Za-z0-9]+:\d+', opt.page):
        p.error('Use a source citation such as E13:28.')
    keys = {v.upper() for v in opt.id}
    terms = [fold(v) for v in opt.terms]
    archive = json.loads((DATA / 'archive.json').read_text(encoding='utf-8'))
    found = 0
    emitted = 0
    if opt.checks:
        with (DATA / 'checks.tsv').open(encoding='utf-8', newline='') as inp:
            rows = [(None, row) for row in csv.DictReader(inp, delimiter='\t')]
    else:
        rows = notes([opt.file] if opt.file else FILES)
        if keys:
            order = {k.upper(): n for n, k in enumerate(opt.id)}
            rows = sorted((r for r in rows if r[1]['id'].upper() in keys),
                          key=lambda r: order[r[1]['id'].upper()])
    for file_name, row in rows:
        code = row['id'].upper()
        if selected is not None and code not in selected:
            continue
        if keys and code not in keys:
            continue
        if opt.study and opt.study.upper() != code.split('-')[0]:
            continue
        if opt.file and file_name != opt.file:
            continue
        if opt.page and not has_page(row, opt.page):
            continue
        if opt.topic and fold(opt.topic) not in fold(row['topic']):
            continue
        if terms and not terms_match(' '.join(v for k, v in row.items() if isinstance(v, str)), terms):
            continue
        found += 1
        if found <= opt.offset or emitted >= opt.limit:
            continue
        emitted += 1
        if opt.checks:
            if opt.format == 'json':
                print(json.dumps(row, ensure_ascii=False))
            else:
                print(code, row['question'])
                if opt.format != 'titles':
                    print(row['result'])
                    print('Reopen with •', row['reopen_if'], '\n')
        else:
            if via_entry and opt.format == 'json':
                row['index_entry'] = via_entry
            show(row, opt.format, archive, opt.links)
    print(f'{found} matching entries, {emitted} displayed. Sources can overlap.', file=sys.stderr)


if __name__ == '__main__':
    main()
