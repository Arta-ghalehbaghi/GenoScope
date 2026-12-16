![GenoScope — DNA composition and six-frame scans. The chart shows GC across 94 orchid records.](docs/banner.svg)

[![Tests](https://github.com/Arta-ghalehbaghi/GenoScope/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Arta-ghalehbaghi/GenoScope/actions/workflows/tests.yml)
![Python 3.10 to 3.14](https://img.shields.io/badge/Python-3.10%E2%80%933.14-116b79)
![Standard library only](https://img.shields.io/badge/dependencies-standard_library-14675e)

# GenoScope

Profile a multi-FASTA file in one command. See how ambiguous DNA affects GC estimates, inspect base counts and compare six reading frames.

[Example CSV](example/profile.csv) · [Results](example/summary.txt) · [Release notes](CHANGELOG.md) · [AI disclosure](#development-and-ai-disclosure)

## Quick start

From the repository folder, run this offline example with Python 3.10 or later. No package installation is required.

```bash
printf '>known\nGCAT\n>uncertain\nGGNN\n' > sample.fa
python3 genoscope.py sample.fa local-run
python3 -m unittest discover -v
```

Look for **66.667% pooled GC**. Four of the six known bases are G or C. The two N positions are excluded. Open `local-run/gc.svg` in a browser to see which record contains them.

## How much does ambiguous DNA change the GC estimate?

The public [Biopython orchid FASTA](https://github.com/biopython/biopython/blob/master/Doc/examples/ls_orchid.fasta) contains 94 records with 67,518 positions. Seven records contain all 541 ambiguous bases. Across the file, 34,547 positions are G or C.

| Denominator | Pooled GC |
|---|---:|
| All 67,518 positions, treating unknowns as non-GC | 51.17% |
| Only the 66,977 unambiguous calls | 51.58% |

The second estimate describes the observed bases. The true composition of missing calls is unknown. Pooled GC weights longer sequences more heavily than shorter ones.

## Reproduce the analysis

In the project folder on macOS or Linux run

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

These counts describe sequence patterns only. The example includes ribosomal RNA and spacer regions, so interpreting the matches as protein-coding genes would be misleading. The tool assumes linear sequences.

## Scope and limitations

- Use small, unaligned DNA files. The program holds all records in memory.
- A low fraction of called bases can make GC estimates sensitive to missing data. Compare the ambiguous count with the record length.
- The six-frame diagnostic uses standard stop codons and ATG only. It does not model alternative starts, splicing, circular boundaries or organism-specific genetic codes.
- These descriptive outputs are intended for learning and exploratory analysis.

## Development and AI disclosure

Arta Ghalehbaghi proposed expanding the project and requested public-data testing and transparent documentation. OpenAI ChatGPT (Codex) designed and wrote this implementation, created and ran the tests, generated the chart and example outputs, and drafted the documentation. The calculations use deterministic Python code. No AI model runs during analysis. This independent example uses public data and contains no assessment files or answer keys.
