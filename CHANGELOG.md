# Release notes

## v1.0.0

First public release candidate for profiling small multi-FASTA datasets.

- Inspect per-record base counts, ambiguity and pooled GC.
- Count complete start-to-stop spans in six reading frames.
- Export a CSV table, SVG chart and summary with the input SHA-256 digest.
- Reproduce the 94-record orchid example using the Python standard library.
- Run 12 offline tests covering parsing, frame counting and report generation.

The six-frame counts describe sequence patterns. They do not establish gene function or expression.
