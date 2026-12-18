"""Check the published search boundaries. Optional OCR check uses local text files only."""
import argparse
import csv
import gzip
import hashlib
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
CAPTION = r'\bd[aeiu]n[sz]m[oau]{1,2}re?\b|\bjaf+e+\b|\bsaad[ei]\b|\bverner\b|\bbom[ea]n\b|\brichards v\b'
NEWS = (r"\b(?:[DBRSH][aeiu]n[sz][mn][oau]{1,2}re?|Bom[ae]n|Bowen E|Elmer D[ieua]n\w*|"
        r"V[ea]rner|Rose ?Bud|Saad[ie]|Jaff?e+|Frank Richards(?: Jr)?|"
        r"Calvin Orr|Francis M\.? Stewart|Greek Social Club|Claude Shaw|William Spence)\b"
        r"|\b(?:cheat(?:ing)?.{0,16}(?:card|swindl)|card (?:shark|sharp|cheat)|marked cards|"
        r"Forsyth.{0,20}(?:raid|card|gambl|club)|gambl.{0,20}(?:raid|club)|private social club)\b"
        r"|(?:Moore.{0,5}Ford|Walton County lynch|Walton lynch)")


def rows(stem):
    with (DATA / (stem + '.tsv')).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def require(cond, why):
    if not cond:
        raise ValueError(why)


def locate(directory, row):
    for base in [row['identifier'] + '_djvu.txt', 'ac-' + row['date'] + '.txt']:
        for ext in ['', '.gz']:
            f = directory / (base + ext)
            if f.is_file():
                return gzip.decompress(f.read_bytes()) if ext else f.read_bytes()
    raise FileNotFoundError(row['date'])


def main():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument('--source-dir', type=Path, help='Folder of OCR texts from trial-newspapers.tsv')
    command.add_argument('--pattern', default=NEWS, help='Python regular expression for local OCR')
    args = command.parse_args()
    a, b = rows('trial-caption-check'), rows('trial-newspapers')
    counts, matches = Counter(), Counter()
    for r in a:
        k = r['index']
        counts[k] += int(r['headings'])
        for name in r['candidates'].split(' | '):
            if name:
                require(re.search(CAPTION, name, re.I), name)
                matches[k] += 1
    require(len(a) == 23 and counts == {'Justia': 1796, 'CAP': 3834}, 'Index scope')
    require(matches == {'Justia': 2, 'CAP': 5}, 'Candidate counts')
    require(len({r['date'] for r in b}) == len(b) == 88, 'Newspaper dates')
    require(all(r['date'] in r['identifier'] for r in b), 'Issue mismatch')
    require(all(r['ocr_url'].endswith('/' + r['identifier'] + '_djvu.txt') for r in b), 'File name')
    require(all(re.fullmatch(r'[0-9a-f]{64}', r['sha256']) for r in a + b), 'Hash format')
    refs = ' '.join(r['verified_references'] for r in b).split()
    require(sorted(refs) == ['X' + str(j) for j in range(714, 722)], 'Page references')
    print('Checked index totals and saved candidates in 23 overlapping listings.')
    print('88 newspaper issue references and eight cited pages. No remote records requested.')
    if args.source_dir is None:
        return
    rx = re.compile(args.pattern, re.I)
    for r in b:
        raw = locate(args.source_dir, r)
        require(len(raw) == int(r['ocr_bytes']), 'Text length changed ' + r['date'])
        require(hashlib.sha256(raw).hexdigest() == r['sha256'], 'Text changed ' + r['date'])
        lines = raw.decode('utf-8').splitlines()
        for i, line in enumerate(lines):
            found = rx.search(line)
            if found:
                print(r['date'], i + 1, line[max(0, found.start()-47):found.end()+59].strip())
    print('Verified and searched all supplied texts. Check the scans before citing a hit.')


if __name__ == '__main__':
    main()
