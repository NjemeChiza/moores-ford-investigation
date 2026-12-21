#!/usr/bin/env python3
"""Verify the offline research edition using only the Python standard library."""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re
import struct
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent
data = root / 'data'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return path.read_text(encoding='utf-8')


def check_url(url):
    t = urlsplit(url)
    require(t.scheme == 'https' and t.netloc and not t.username and not t.password, 'Bad URL ' + url)


def main():
    archive = json.loads(read(data / 'archive.json'))
    total = sum(x['n'] for x in archive.values())
    require(total == 9907 and len(archive) == 59, 'Unexpected size for the November 2026 release')
    for key, rec in archive.items():
        check_url(rec['u'])
        require(rec['catalog'].isdigit() and rec['id'].isdigit(), 'Invalid catalog ID ' + key)
        rounded = int(struct.unpack('>f', struct.pack('>f', rec['size']))[0])
        require(rounded == rec['catalog_size'], 'Review size difference ' + key)
        require(re.fullmatch('[0-9a-f]{64}', rec['hash']) and rec['size'] > 0, 'Invalid object metadata ' + key)
    notes = {}
    refs = collections.defaultdict(set)
    groups = collections.Counter()
    for file in sorted(data.glob('*.jsonl')):
        for line in read(file).splitlines():
            entry = json.loads(line)
            code = entry['id']
            require(code not in notes, 'Duplicate ID ' + code)
            require('\\u0000' not in line and '\ufffd' not in line, 'Encoding error in ' + code)
            notes[code] = entry
            groups[entry['type']] += 1
            for key in entry.get('pages', []):
                file_id, number = key.split(':')
                require(0 < int(number) <= archive[file_id]['n'], 'Invalid citation ' + key)
                refs[key].add(code)
            for label, url in entry.get('links', []):
                check_url(url)
    for code, entry in notes.items():
        for other in entry.get('related', []):
            require(other in notes, 'Unresolved reference ' + code + ' to ' + other)
    pages = list(csv.DictReader(read(data / 'pages.tsv').splitlines(), delimiter='\t'))
    require(len(pages) == len(refs) and {x['page'] for x in pages} == set(refs), 'Source index coverage')
    for row in pages:
        ids = row['ids'].split()
        require(set(ids) == refs[row['page']] and int(row['entries']) == len(ids) == len(set(ids)), 'Index error ' + row['page'])
    checks = list(csv.DictReader(read(data / 'checks.tsv').splitlines(), delimiter='\t'))
    for row in checks:
        require(row['result'] and row['reopen_if'], 'Missing finding ' + row['id'])
        for i in range(1, int(row['pages']) + 1):
            code = '{}-{:02}'.format(row['id'], i)
            require(code in notes and notes[code]['topic'] == row['title'], 'Missing or incorrect study entry ' + code)
    require(sum(int(r['pages']) for r in checks) == groups['Studies'], 'Study count')
    page = read(root / 'Casebook.html')
    bundle = json.loads(page.split('id="archive">', 1)[1].split('</script>', 1)[0])
    require(bundle['arch'] == archive, 'Browser archive mismatch')
    require(len(bundle['cards']) == len(notes), 'Browser count mismatch')
    for x in bundle['cards']:
        record = notes[x['i']]
        for a, b in [('k','type'), ('g','topic'), ('h','heading'), ('m','detail'), ('s','context'), ('u','limits'), ('r','pages'), ('a','links'), ('j','related')]:
            require(x.get(a) == record.get(b), 'Browser field mismatch ' + x['i'])
    release = list(csv.DictReader(read(data / 'release.tsv').splitlines(), delimiter='\t'))
    seen = set()
    reused_pages = set()
    for r in release:
        code = r['id']
        require(re.fullmatch(r'K[0-9]{3,}', code) and code not in seen, 'Bad release ID ' + code)
        seen.add(code)
        require(all(v and v.strip() for v in r.values()), 'Missing field ' + code)
        expanded = []
        for part in r['pages'].split():
            file_id, ranges = part.split(':')
            for term in ranges.split(','):
                span = [int(v) for v in term.split('-')]
                require(0 < span[0] <= span[-1] <= archive[file_id]['n'], 'Invalid page range ' + code)
                expanded.extend(f'{file_id}:{n}' for n in range(span[0], span[-1] + 1))
        require(expanded == r['references'].split(), 'Inconsistent pages ' + code)
        reused_pages.update(expanded)
        for ref in r['notes'].split():
            require(ref in notes or ref + '-01' in notes, 'Missing casebook reference ' + ref)
    require(len(seen) >= 94, 'Release table incomplete')
    print(f'{len(seen)} release entries, {len(reused_pages)} distinct source pages.')
    for r in release:
        note = notes[r['id']]
        require(note['type'] == 'Release contacts' and
                note['pages'] == list(dict.fromkeys(r['references'].split())) and
                note['detail'] == r['evidence'] + ' ' + r['further contact'] and
                note['limits'] == r['limit'], 'Release table mismatch ' + r['id'])

    def table(stem):
        return list(csv.DictReader(read(data / (stem + '.tsv')).splitlines(), delimiter='\t'))

    update = table('studies-2026-12-21-c')
    article = read(root / 'STUDIES-2026-12-21-C.md')
    require(len(update) == 79, 'Missing study in B386–B464')
    for n, row in enumerate(update, 386):
        code = f'B{n}'
        require(row['study'] == code and all(row.values()), 'Missing study field ' + code)
        require(f"### {code} · {row['subject']}" in article and
                f"{row['finding']} {row['limits']}" in article, 'Study text mismatch ' + code)
        locators, urls = row['locators'].split(), row['public_urls'].split()
        require(len(set(locators)) == len(locators) == len(urls), 'Source pairs ' + code)
        for url in urls:
            check_url(url)

    register = table('review-B464')
    expected = {f'{r["file"]}:{i}' for r in table('coverage-2026-12-21')
                for i in range(1, int(r['pdf_pages']) + 1)}
    require(len(register) == 9907 and {r['position'] for r in register} == expected,
            'Missing or duplicate PDF positions')
    accessible = [r for r in register if r['accessible'] == 'yes']
    require(len(accessible) == 8437 and all((r['review_flags'] == 'H') ==
            (r['accessible'] == 'no') for r in register), 'Access classification')
    require([sum(int(r[col]) for r in accessible) for col in ('cited_B385', 'cited_B464')]
            == [3378, 3804], 'Accessible citation totals')
    require([sum(flag in r['review_flags'] for r in accessible) for flag in 'NVS']
            == [1807, 3775, 2475], 'Review counts')
    final = [r for r in register if r['final_162'] != '-']
    require(len(final) == 162 and all('V' in r['final_162'] for r in final),
            'Final visual review')
    require([sum(flag in r['final_162'] for r in final) for flag in 'SAD']
            == [118, 64, 15] and sum(int(r['cited_B464']) for r in final) == 81,
            'Final review classifications')
    print('B386–B464, 9,907 PDF positions and the final 162 reviews verified.')

    physical = table('physical')
    mapped = {}
    for n, row in enumerate(physical, 1):
        code = row['id']
        require(code == f'F{n:03}' and all(row.values()), 'Bad F entry ' + code)
        note = notes[code]
        expanded = []
        for phrase in row['pages'].split():
            name, ranges = phrase.split(':')
            for part in ranges.split(','):
                span = [int(x) for x in part.split('-')]
                require(0 < span[0] <= span[-1] <= (57 if name == 'M' else archive[name]['n']),
                        'Invalid physical source ' + code)
                expanded.extend(f'{name}:{j}' for j in range(span[0], span[-1] + 1))
        expanded = list(dict.fromkeys(expanded))
        require(expanded == row['references'].split(), 'Expansion error ' + code)
        mapped[code] = expanded
        require([v for v in expanded if not v.startswith('M:')] == note.get('pages', []),
                'Physical page mismatch ' + code)
        for ref in expanded:
            if ref.startswith('M:'):
                route = 'https://archive.org/details/MooresFordMurders/page/n' + str(int(ref[2:]) - 1) + '/mode/1up'
                require([ref, route] in note['links'], 'Later scan link ' + code)
        require(note['detail'] == row['source'] + '\n' + row['question'] + ' ' + row['finding'] and
                note['limits'] == row['limit'] and note['topic'] == row['section'] and
                note['context'] == ' · '.join([row['status'], row['sent'], row['reply']]) and
                note['heading'].endswith(row['item']), 'Physical content mismatch ' + code)
    require(len(physical) == groups['Physical evidence'] >= 221, 'Physical table missing rows')
    positions = table('specimens')
    wanted = {(file, f'{letter}{n}') for file, letter, end in [
              ('44-1421', 'Q', 85), ('44-1421', 'K', 9), ('44-1487', 'Q', 5), ('44-1487', 'K', 1)]
              for n in range(1, end + 1)}
    keys = {(r['case'], r['position']) for r in positions}
    require(len(keys) == len(positions) and wanted <= keys, 'Specimen coverage or duplicate')
    for row in positions:
        require(all(row.values()) and all(v in mapped for v in row['rows'].split()), 'Specimen entry')
        if row['case'] == '44-1487':
            require(all(162 <= int(v[1:]) <= 168 for v in row['rows'].split()), 'Mixed case keys')
    jobs = table('laboratory')
    for ix, row in enumerate(jobs, 1):
        require(row['id'] == f'D{ix:02}' and all(row.values()), 'Group ID or blank field')
        pages = list(dict.fromkeys(p for v in row['rows'].split() for p in mapped[v]))
        require(pages == row['references'].split(), 'Group page list ' + row['id'])
    all_refs = {p for v in mapped.values() for p in v}
    print(f'{len(mapped)} physical entries, {len(all_refs)} pages including later material, '
          f'{len(keys)} positions across two files, {len(jobs)} research groups.')
    for md in root.glob('*.md'):
        for link in re.findall(r'\]\(([^\n]+?)\)', read(md)):
            if link.startswith(('<https://', 'https://')):
                check_url(link.strip('<>'))
            else:
                require((root / link.partition('#')[0]).is_file(), 'Broken local link ' + link)
    checksums = read(root / 'SHA256SUMS').splitlines()
    for row in checksums:
        digest, filename = row.split('  ', 1)
        require(hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest, 'Changed file ' + filename)
    print(f"{len(notes):,} notes, {len(checks)} studies, {len(refs):,} cited pages, {len(archive)} federal objects.")
    print(f"{len(checksums)} local checksums verified. No external links were fetched.")


if __name__ == '__main__':
    main()
