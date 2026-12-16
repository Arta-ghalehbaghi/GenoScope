"""GenoScope: composition and six-frame diagnostics for short DNA records."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

ALPHABET = 'ACGTRYSWKMBDHVN'


def reverse_complement(seq):
    return seq.translate(str.maketrans(ALPHABET, 'TGCAYRSWMKVHDBN'))[::-1]


def records(text):
    seen = set()
    if not text.lstrip().startswith('>'):
        raise ValueError('Expected FASTA header')
    for block in text.strip()[1:].split('\n>'):
        header, _, body = block.partition('\n')
        key = header.split()[0] if header.strip() else ''
        seq = ''.join(body.split()).upper()
        if not key or key in seen or not seq or set(seq) - set(ALPHABET):
            raise ValueError(f'Invalid or duplicate record: {key!r}')
        seen.add(key)
        yield key, seq
    if not seen:
        raise ValueError('Empty FASTA')


def spans(seq, offset):
    """Count outermost complete ATG-to-stop spans. Unknown codons break spans."""
    active = False
    hits = 0
    for pos in range(offset, len(seq)-2, 3):
        triplet = seq[pos:pos+3]
        if set(triplet) - set('ACGT'):
            active = False
        elif triplet == 'ATG':
            active = True
        elif triplet in ('TAA', 'TGA', 'TAG'):
            hits += int(active)
            active = False
    return hits


def profile(key, seq):
    bases = Counter(seq)
    called = sum(bases[b] for b in 'ACGT')
    gc = round(100*(bases['C']+bases['G'])/called, 3) if called else None
    row = dict(identifier=key, nt=len(seq), gc_pct=gc, ambiguous=len(seq)-called)
    for base in 'ACGT':
        row[base] = bases[base]
    for strand, dna in [('plus', seq), ('minus', reverse_complement(seq))]:
        for offset in range(3):
            row[f'{strand}{offset+1}'] = spans(dna, offset)
    return row


def chart(rows):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" viewBox="0 0 900 420">',
           '<rect width="900" height="420" fill="#061c2c"/>',
           '<g fill="white" font-family="sans-serif">',
           '<text x="40" y="46" font-size="24">GenoScope  /  GC content by record</text>']
    for tick in range(0,101,20):
        y = 350-2.6*tick
        svg.append(f'<text x="20" y="{y+5}">{tick}%</text><path d="M75 {y}h790" stroke="#2d495e"/>')
    for i, row in enumerate(rows):
        if row['gc_pct'] is not None:
            x = 75 + (i+.5)*790/len(rows)
            y = 350-2.6*row['gc_pct']
            color = '#ffbd60' if row['ambiguous'] else '#54e8d2'
            svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"><title>Record {i+1}, {row["gc_pct"]}%</title></circle>')
    svg.append('<text x="75" y="393">Input order (left to right)     •     Gold indicates ambiguous bases     •     Undefined GC omitted</text></g></svg>')
    return '\n'.join(svg)


def run(source, out):
    raw = source.read_bytes()
    text = raw.decode('utf-8-sig').replace('\r\n', '\n')
    rows = [profile(k, s) for k, s in records(text)]
    out.mkdir(parents=True, exist_ok=True)
    with (out/'profile.csv').open('w', newline='', encoding='utf8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out/'gc.svg').write_text(chart(rows), encoding='utf8')
    digest = hashlib.sha256(raw).hexdigest()
    counts = {k:sum(r[k] for r in rows) for k in rows[0] if k not in ('identifier','gc_pct')}
    valid = counts['nt']-counts['ambiguous']
    gc = 100*(counts['C']+counts['G'])/valid if valid else None
    summary = [f'SHA256 {digest}', f'Records {len(rows)}',
               f"Records with ambiguity {sum(bool(r['ambiguous']) for r in rows)}",
               f'Pooled GC (%) {round(gc,3) if valid else "undefined"}']
    summary.extend(f'{k} {v}' for k,v in counts.items())
    (out/'summary.txt').write_text('\n'.join(summary)+'\n', encoding='utf8')
    print(*summary, sep='\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    try:
        run(args.source, args.output)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
