# Binary Decompilation in the Modern Era (2026)

This repository provides the list of surveyed papers, extracted
research data, and visualization scripts accompanying our survey,
"Binary Decompilation in the Modern Era: A Taxonomy, Literature Review, and Future Perspectives."

## Repository Contents

| Component | Description |
|---|---|
| `0_figure.py` | Publication timeline and venue distribution. |
| `1_figure.py` | Analysis toolchain distribution. |
| `2_figure.py` | Learning objectives, model families, architectures, and input-length constraints. |
| `3_figure.py` | Benchmark suite distribution. |
| `4_figure.py` | Compiler configurations, binary formats, ISA targets, optimization levels, and obfuscation techniques. |
| `*_merged_*.csv` | Processed datasets used for quantitative analysis and visualization. |
| `*.pdf`, `*.png` | Generated figures presented in the survey. |

## Requirements

- Python 3
- pandas
- matplotlib
- NumPy

Install the required dependencies:

    pip install pandas matplotlib numpy

## Reproducing the Figures

Run the corresponding Python scripts from the repository directory:

    python 0_figure.py
    python 1_figure.py
    python 2_figure.py
    python 3_figure.py
    python 4_figure.py

## Research Artifacts

The datasets and visualization scripts are provided to support
research transparency, reproducibility, and further investigation
of binary decompilation research.