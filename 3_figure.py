import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import re


# ============================================================
# Input / output files
# ============================================================

PAPER_FILE = "0_paper_analysis_26_final.csv"
BENCHMARK_FILE = "4_compiler_configuration.csv"

OUTPUT_FILE = "3_benchmark_suites_horizontal_stacked.pdf"
DEBUG_FILE = "3_merged_3_benchmark_with_expected_subsection.csv"


# ============================================================
# Normalization helpers
# ============================================================

def clean_text(x):
    if pd.isna(x):
        return ""

    x = str(x).strip()
    x = re.sub(r"\s+", " ", x)

    return x


def normalize_key(x):

    x = clean_text(x).lower()

    x = x.replace("_", "-")
    x = x.replace("{", "").replace("}", "")
    x = x.replace(":", " ")
    x = x.replace("–", "-").replace("—", "-")
    x = re.sub(r"\s+", " ", x).strip()

    # Normalize author variants
    x = x.replace(" et al.", " et al")
    x = x.replace(" etal", " et al")
    x = x.replace("\\etal", "et al")

    # Remove numeric variants
    x = re.sub(
        r"\s*\(\d+\)\s*",
        "",
        x
    ).strip()

    aliases = {

        "phoenix": "phoenix",
        "dream++": "dream++",

        "d-helix": "d-helix",
        "d helix": "d-helix",

        "dsmith": "dsmith",
        "dsmit h": "dsmith",

        "dire": "dire",
        "pidarci": "pidarci",
        "decomperson": "decomperson",

        "decompile bench": "decompile-bench",
        "decompile-bench": "decompile-bench",

        "llm4decompile": "llm4decompile",

        "rnn-dec": "rnn-dec",
        "rnn-based": "rnn-dec",

        "varbert": "varbert",

        "resym": "resym",
        "re sym": "resym",

        "trex": "trex",
        "hext5": "hext5",
        "bint5": "bint5",
        "armqwen2": "armqwen2",

        "fuzzflesh": "fuzzflesh",
        "bin2wrong": "bin2wrong",
        "pseudofix": "pseudofix",

        "dragon": "dragon",
        "hyres": "hyres",
        "gennm": "gennm",

        "switch-ast": "switch-ast",
        "sailr": "sailr",

        "tygr": "tygr",
        "dirty": "dirty",
        "stir": "stir",
        "osprey": "osprey",
        "neurdp": "neurdp",
        "n-bref": "n-bref",
        "funcre": "funcre",

        "debin": "debin",
        "typeminer": "typeminer",
        "retypd": "retypd",
        "eklavya": "eklavya",

        "unstrip": "unstrip",
        "recompile": "recompile",
        "erase": "erase",
        "codebook": "codebook",

        "r2i": "r2i",
        "discscope": "discscope",
        "asmdepictor": "asmdepictor",
        "smt-based": "smt-based",
        "decfuzzer": "decfuzzer",

        "foxdec": "foxdec",
        "revenge": "revenge",
        "coda": "coda",
        "neutron": "neutron",

        "btc": "btc",
        "bed": "bed",
        "degpt": "degpt",
        "slade": "slade",
        "dewolf": "dewolf",
        "psychec": "psychec",

        # Benchmark-system aliases
        "sok-goto": "behner et al",
        "sok goto": "behner et al",
        "ghidra": "votipka et al",

        "rev.ng-c": "rev.ng-c",
        "revng-c": "rev.ng-c",
        "lissom": "lissom",
        "vedant et al": "vedant et al",
    }

    return aliases.get(x, x)


def to_binary(x):
    return (
        1
        if clean_text(x).upper() == "TRUE"
        else 0
    )


# ============================================================
# Load CSV files
# ============================================================

papers = pd.read_csv(
    PAPER_FILE
)

bench = pd.read_csv(
    BENCHMARK_FILE
)

papers.columns = (
    papers.columns
    .str.strip()
)

bench.columns = (
    bench.columns
    .str.strip()
)


# ============================================================
# Required columns
# ============================================================

required_paper_cols = {
    "Expected Sub Section",
    "Paper Title",
    "System of the paper",
    "Year",
}


required_benchmark_cols = {
    "System",
    "Coreutils",
    "RandGen",
    "Contest",
    "RepoMiner",
    "Other Utilities",
    "Malware",
}


missing_paper_cols = (
    required_paper_cols
    - set(papers.columns)
)


missing_benchmark_cols = (
    required_benchmark_cols
    - set(bench.columns)
)


if missing_paper_cols:
    raise ValueError(
        f"Missing columns in {PAPER_FILE}: "
        f"{missing_paper_cols}"
    )


if missing_benchmark_cols:
    raise ValueError(
        f"Missing columns in {BENCHMARK_FILE}: "
        f"{missing_benchmark_cols}"
    )


# ============================================================
# Prepare paper-analysis table
# ============================================================

papers["System_clean"] = (
    papers["System of the paper"]
    .apply(clean_text)
)


papers["Expected Sub Section"] = (
    papers["Expected Sub Section"]
    .apply(clean_text)
)


papers["paper_key"] = (
    papers["System_clean"]
    .apply(normalize_key)
)


paper_lookup = (
    papers
    .drop_duplicates(
        "paper_key",
        keep="first"
    )
    [
        [
            "paper_key",
            "Expected Sub Section",
            "Paper Title",
            "System of the paper",
            "Year",
        ]
    ]
    .rename(
        columns={
            "Year": "Paper Year"
        }
    )
)


# ============================================================
# Prepare benchmark table
# ============================================================

bench["System"] = (
    bench["System"]
    .apply(clean_text)
)


bench["paper_key"] = (
    bench["System"]
    .apply(normalize_key)
)


manual_expected_subsection = {

    "lissom":
        "4.3 Expression Simplification",

    "rev.ng-c":
        "3.1 Traditional Decompilation",

    "vedant et al":
        "4.1 Type Recovery",
}


# ============================================================
# Convert benchmark columns to binary
# ============================================================

raw_benchmark_cols = [
    "Contest",
    "RandGen",
    "RepoMiner",
    "Malware",
    "Coreutils",
    "Other Utilities",
]


bench_binary = (
    bench.copy()
)


for col in raw_benchmark_cols:
    bench_binary[col] = (
        bench_binary[col]
        .apply(to_binary)
    )


# ============================================================
# Merge Coreutils + Other Utilities
# into one Open-Source Utilities category
# ============================================================

# Logical OR:
# if a study uses Coreutils, another utility, or both,
# it contributes only once to Open-Source Utilities.

bench_binary["Open-Source Utilities"] = (
    (
        bench_binary["Coreutils"]
        +
        bench_binary["Other Utilities"]
    ) > 0
).astype(int)


# Final five benchmark categories
benchmark_cols = [
    "Contest",
    "RandGen",
    "RepoMiner",
    "Malware",
    "Open-Source Utilities",
]


# ============================================================
# Merge Expected Sub Section
# ============================================================

df = bench_binary.merge(

    paper_lookup,

    on="paper_key",

    how="left",

    validate="many_to_one",
)


# ============================================================
# Manual subsection assignments
# ============================================================

for key, subsection in (
    manual_expected_subsection.items()
):

    mask = (
        df["Expected Sub Section"].isna()
        &
        (df["paper_key"] == key)
    )

    df.loc[
        mask,
        "Expected Sub Section"
    ] = subsection

    df.loc[
        mask,
        "System of the paper"
    ] = df.loc[
        mask,
        "System"
    ]


# ============================================================
# Report unmatched systems
# ============================================================

unmatched = (
    df[
        df["Expected Sub Section"].isna()
    ]
    [
        [
            "System",
            "paper_key",
        ]
    ]
    .drop_duplicates()
    .sort_values(
        "System"
    )
)


if not unmatched.empty:

    print(
        "\nWARNING: Unmatched benchmark systems:\n"
    )

    print(
        unmatched.to_string(
            index=False
        )
    )


df = (
    df
    .dropna(
        subset=[
            "Expected Sub Section"
        ]
    )
    .copy()
)


# ============================================================
# Figure format
# ============================================================

plt.rcParams.update({

    "font.family":
        "serif",

    "font.serif":
        ["DejaVu Serif"],

    "font.size":
        50,

    "axes.titlesize":
        50,

    "axes.labelsize":
        50,

    "xtick.labelsize":
        50,

    "ytick.labelsize":
        50,

    "legend.fontsize":
        38,

    "font.weight":
        "bold",
})


# ============================================================
# Expected subsection order
# ============================================================

expected_order = [

    "3.1 Traditional Decompilation",
    "3.2 Dynamic Decompilation",
    "3.3 Byte-Equivalent Translation Decompilation",
    "3.4 Neural Decompilation",

    "4.1 Type Recovery",
    "4.2 Control-Flow Structuring",
    "4.3 Expression Simplification",
    "4.4 Compiler Idiom Recovery",
    "4.5 Function Name Recovery",
    "4.6 Variable Name Recovery",
    
    "4.8 Code Refinement",
    "4.7 Code Summarization",

    "6.1 Correctness Evaluation",
    "6.2 Usability Evaluation",
    "6.3 Readability Evaluation",
]


# ============================================================
# Compact G/T/E notation
# ============================================================

category_labels = {

    # G
    "3.1 Traditional Decompilation":
        "G1 Traditional",

    "3.2 Dynamic Decompilation":
        "G2 Dynamic",

    "3.3 Byte-Equivalent Translation Decompilation":
        "G3 Byte-Equivalent",

    "3.4 Neural Decompilation":
        "G4 Neural",

    # T
    "4.1 Type Recovery":
        "T1 Type Recovery",

    "4.2 Control-Flow Structuring":
        "T2 Control-Flow Structuring",

    "4.3 Expression Simplification":
        "T3 Expression Simplification",

    "4.4 Compiler Idiom Recovery":
        "T4 Compiler Idiom Recovery",

    "4.5 Function Name Recovery":
        "T5 Function Name Recovery",

    "4.6 Variable Name Recovery":
        "T6 Variable Name Recovery",

    "4.7 Code Refinement":
        "T7 Code Refinement",

    "4.8 Code Summarization":
        "T8 Code Summarization",



    # E
    "6.1 Correctness Evaluation":
        "E1 Correctness",

    "6.2 Usability Evaluation":
        "E2 Usability",

    "6.3 Readability Evaluation":
        "E3 Readability",
}


# ============================================================
# Categories actually present
# ============================================================

existing_categories = set(
    df["Expected Sub Section"]
)


category_order = [
    cat
    for cat in expected_order
    if cat in existing_categories
]


extra_categories = sorted(
    existing_categories
    -
    set(category_order)
)


category_order += extra_categories


for cat in extra_categories:
    category_labels[cat] = cat


# ============================================================
# Legend groups
# ============================================================

generation_categories = [

    "3.1 Traditional Decompilation",
    "3.2 Dynamic Decompilation",
    "3.3 Byte-Equivalent Translation Decompilation",
    "3.4 Neural Decompilation",
]


task_categories = [

    "4.1 Type Recovery",
    "4.2 Control-Flow Structuring",
    "4.3 Expression Simplification",
    "4.4 Compiler Idiom Recovery",
    "4.5 Function Name Recovery",
    "4.6 Variable Name Recovery",
    "4.7 Code Refinement",
    "4.8 Code Summarization",
]


evaluation_categories = [

    "6.1 Correctness Evaluation",
    "6.2 Usability Evaluation",
    "6.3 Readability Evaluation",
]


generation_categories = [
    c
    for c in generation_categories
    if c in category_order
]


task_categories = [
    c
    for c in task_categories
    if c in category_order
]


evaluation_categories = [
    c
    for c in evaluation_categories
    if c in category_order
]


# ============================================================
# Colors
# ============================================================

cmap = plt.get_cmap(
    "tab20"
)


category_colors = {
    cat:
        cmap(i % 20)

    for i, cat
    in enumerate(category_order)
}


# ============================================================
# Aggregate benchmark suites
# ============================================================

bench_grouped = (
    df
    .groupby(
        "Expected Sub Section"
    )[benchmark_cols]
    .sum()
    .reindex(
        category_order
    )
    .fillna(0)
)


# ============================================================
# Sort benchmark suites by total
# Largest appears at top in horizontal plot
# ============================================================

column_order = (
    bench_grouped
    .sum(axis=0)
    .sort_values(
        ascending=True
    )
    .index
)


bench_grouped = (
    bench_grouped[
        column_order
    ]
)


# ============================================================
# Print benchmark totals
# ============================================================

benchmark_totals = (
    bench_grouped
    .sum(axis=0)
    .sort_values(
        ascending=False
    )
)


print(
    "\nBenchmark category totals:\n"
)


print(
    benchmark_totals.to_string()
)


# ============================================================
# Plot
# ============================================================

fig, ax = plt.subplots(
    figsize=(
        34,
        23
    )
)


y_positions = np.arange(
    len(
        bench_grouped.columns
    )
)


left = np.zeros(
    len(
        bench_grouped.columns
    )
)


# ============================================================
# Horizontal stacked bars
# ============================================================

for category in bench_grouped.index:

    values = (
        bench_grouped
        .loc[category]
        .to_numpy(
            dtype=float
        )
    )

    ax.barh(
        y_positions,
        values,
        left=left,
        color=category_colors[category],
        edgecolor="black",
        linewidth=1.1,
        height=0.62,
    )

    left += values


# ============================================================
# Totals at end of bars
# ============================================================

totals = (
    left.copy()
)


max_count = (
    int(
        totals.max()
    )
    if len(totals)
    else 1
)


# 15% headroom
headroom = max(
    1,
    int(
        np.ceil(
            max_count * 0.15
        )
    )
)


target_max = (
    max_count
    +
    headroom
)


# ============================================================
# Tick interval
# ============================================================

if target_max <= 6:

    tick_step = 1

elif target_max <= 12:

    tick_step = 2

elif target_max <= 25:

    tick_step = 5

elif target_max <= 60:

    tick_step = 10

else:

    tick_step = 20


x_limit = 50

# int(
#     np.ceil(
#         target_max
#         /
#         tick_step
#     )
#     *
#     tick_step
# )


# ============================================================
# X-axis
# ============================================================

ax.set_xlim(
    0,
    # x_limit
    50
)


ax.set_xticks(
    np.arange(
        0,
        x_limit + tick_step,
        tick_step
    )
)


label_offset = (
    x_limit * 0.018
)


for ypos, total in enumerate(
    totals
):

    if total > 0:

        ax.text(
            total + label_offset,
            ypos,
            f"{int(total)}",
            ha="left",
            va="center",
            fontsize=31,
            fontweight="bold",
        )


# ============================================================
# Axis formatting
# ============================================================

ax.set_xlabel(
    "Number of Studies"
)


ax.set_ylabel(
    ""
)


ax.set_yticks(
    y_positions
)


benchmark_display_labels = {

    "Contest":
        "Programming Contest Benchmarks",

    "RandGen":
        "Randomly Generated Programs",

    "RepoMiner":
        "Repository-Mined Programs",

    "Malware":
        "Malware Datasets",

    "Open-Source Utilities":
        "Open-Source Utilities",
}


ax.set_yticklabels(
    [
        benchmark_display_labels.get(
            col,
            col
        )
        for col in bench_grouped.columns
    ]
)


ax.grid(
    True,
    axis="x",
    alpha=0.25
)


ax.set_axisbelow(
    True
)


# ============================================================
# Legend helper
# ============================================================

def make_handles(categories):

    return [

        plt.Rectangle(
            (0, 0),
            1,
            1,
            facecolor=
                category_colors[cat],
            edgecolor=
                "black"
        )

        for cat
        in categories
    ]


# ============================================================
# G1--G4 legend
# ============================================================

generation_legend = fig.legend(

    make_handles(
        generation_categories
    ),

    [
        category_labels[c]
        for c in generation_categories
    ],

    loc="upper center",

    bbox_to_anchor=(
        0.28,
        0.985
    ),

    ncol=2,

    frameon=False,

    title=
        "Full-Pipeline Generations",

    columnspacing=1.1,

    handletextpad=0.4,
)


plt.setp(
    generation_legend.get_title(),
    fontsize=40,
    fontweight="bold"
)


# ============================================================
# E1--E3 legend
# ============================================================

evaluation_legend = fig.legend(

    make_handles(
        evaluation_categories
    ),

    [
        category_labels[c]
        for c in evaluation_categories
    ],

    loc="upper center",

    bbox_to_anchor=(
        0.75,
        0.985
    ),

    ncol=2,

    frameon=False,

    title=
        "Evaluation Objectives",

    columnspacing=1.1,

    handletextpad=0.4,
)


plt.setp(
    evaluation_legend.get_title(),
    fontsize=40,
    fontweight="bold"
)


# ============================================================
# T1--T8 legend
# ============================================================

task_legend = fig.legend(

    make_handles(
        task_categories
    ),

    [
        category_labels[c]
        for c in task_categories
    ],

    loc="upper center",

    bbox_to_anchor=(
        0.50,
        0.82
    ),

    ncol=4,

    frameon=False,

    title=
        "Decompilation Tasks",

    columnspacing=1.2,

    handletextpad=0.4,
)


plt.setp(
    task_legend.get_title(),
    fontsize=40,
    fontweight="bold"
)


# ============================================================
# Layout
# ============================================================

plt.tight_layout(
    rect=[
        0,
        0,
        1,
        0.66
    ]
)


# ============================================================
# Save
# ============================================================

plt.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight"
)


# ============================================================
# Save debug CSV
# ============================================================

df.to_csv(
    DEBUG_FILE,
    index=False
)


# ============================================================
# Report outputs
# ============================================================

print(
    f"\nSaved figure to: "
    f"{OUTPUT_FILE}"
)


print(
    f"Saved merged debug CSV to: "
    f"{DEBUG_FILE}"
)


print(
    f"Rows plotted: "
    f"{len(df)}"
)


print(
    f"Expected Sub Section categories used: "
    f"{len(category_order)}"
)


plt.show()