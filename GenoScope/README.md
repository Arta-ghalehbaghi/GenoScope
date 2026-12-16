# GenoScope
**How much does ambiguous DNA change the GC estimate?**

A Python tool for exploring base composition and strand-specific patterns in small, unaligned DNA datasets.

![GC by record with ambiguous sequences highlighted](example/gc.svg)

## A case study in orchids

The public [Biopython orchid FASTA](https://github.com/biopython/biopython/blob/master/Doc/examples/ls_orchid.fasta) contains 94 records with 67,518 positions. Seven records contain all 541 ambiguous bases. Across the file, 34,547 positions are G or C.

| Denominator | Pooled GC |
|---|---:|
| All 67,518 positions, treating unknowns as non-GC | 51.17% |
| Only the 66,977 unambiguous calls | 51.58% |

The second estimate describes the observed bases. The true composition of missing calls is unknown. Pooled GC weights longer sequences more heavily than shorter ones.

## Reproduce the analysis

Use Python 3.9+ with the standard library. In the project folder on macOS or Linux run

```bash
python3 -m unittest -v
curl -fL https://raw.githubusercontent.com/biopython/biopython/master/Doc/examples/ls_orchid.fasta -o orchids.fa
python3 genoscope.py orchids.fa local-run
diff -r example local-run
```

A successful comparison prints nothing. The upstream file may change. Compare the SHA-256 digest in [summary.txt](example/summary.txt) before interpreting differences. The original sequences remain at the source. For your own data replace orchids.fa with a UTF-8 multi-FASTA file. Use unique IDs and IUPAC DNA letters. Choose a fresh output directory because files of the same name are replaced.

## Reading the outputs

- [profile.csv](example/profile.csv) gives per-record A/C/G/T counts, length, ambiguous positions, GC percentage and six frame counts. Blank GC means no called bases. Treat identifiers as text when importing spreadsheets.
- [gc.svg](example/gc.svg) plots each record in input order. Gold marks records with ambiguity. Hover over points in a browser for details.
- [summary.txt](example/summary.txt) gives the input fingerprint and totals.

## Six-frame diagnostic

Columns plus1–3 use offsets 0–2 on the original sequence. Minus1–3 use the reverse complement. Each frame counts complete spans from the first ATG to the next in-frame TAA, TAG or TGA. Nested starts share one count. Ambiguous codons reset the scan. Partial spans are discarded.

These counts describe sequence patterns only. The example includes ribosomal RNA and spacer regions, so interpreting the matches as protein-coding genes would be misleading. The tool assumes linear sequences and reads the dataset into memory.

## Development and AI disclosure

Arta Ghalehbaghi proposed expanding the project and requested public-data testing and transparent documentation. OpenAI ChatGPT (Codex) designed and wrote this implementation, created and ran the tests, generated the chart and example outputs, and drafted the documentation. The calculations use deterministic Python code. No AI model runs during analysis. This independent example uses public data and contains no assessment files or answer keys.
