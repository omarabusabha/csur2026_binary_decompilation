import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import re


# ============================================================
# Input / output files
# ============================================================

PAPER_FILE = "0_paper_analysis_26_final.csv"
BENCHMARK_FILE = "4_compiler_configuration.csv"
OUTPUT_FILE = "4_compilation_settings_by_expected_subsection.pdf"
DEBUG_FILE = "4_merged_compilation_settings_with_expected_subsection.csv"


# ============================================================
# Normalization helpers
# ============================================================

def clean_text(x):
    """Basic whitespace cleanup."""
    if pd.isna(x):
        return ""
    x = str(x).strip()
    x = re.sub(r"\s+", " ", x)
    return x


def normalize_key(x):
    """
    Normalize system names for joining 3_benchmark.csv with
    0_paper_analysis_26_final.csv. This is only for matching.
    """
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

    # Remove numeric variants such as PsycheC (1), PsycheC (2), Lissom (2)
    x = re.sub(r"\s*\(\d+\)\s*", "", x).strip()

    aliases = {
        # Capitalization / punctuation variants
        "phoenix": "phoenix",
        "dream++": "dream++",
        "d-helix": "d-helix",
        "d helix": "d-helix",
        "d-helix": "d-helix",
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

        # Benchmark-table systems that are named differently from the paper-analysis CSV.
        # Keep these only if you intend those rows to inherit the paper-analysis subsection.
        "sok-goto": "behner et al",
        "sok goto": "behner et al",
        "ghidra": "votipka et al",

        # Rows that do not currently appear in the provided 0_paper_analysis_26_final.csv.
        # They are handled below by manual_expected_subsection if no merge match exists.
        "rev.ng-c": "rev.ng-c",
        "revng-c": "rev.ng-c",
        "lissom": "lissom",
        "vedant et al": "vedant et al",
    }
    return aliases.get(x, x)


def to_binary(x):
    """
    Convert TRUE/FALSE-like fields into 1/0.
    For this CSV, only exact TRUE counts as 1; FALSE, Not used,
    Used for labels, blank, and other notes count as 0.
    """
    return 1 if clean_text(x).upper() == "TRUE" else 0


# ============================================================
# Load CSV files
# ============================================================

papers = pd.read_csv(PAPER_FILE)
bench = pd.read_csv(BENCHMARK_FILE)

papers.columns = papers.columns.str.strip()
bench.columns = bench.columns.str.strip()


# ============================================================
# Validate required columns
# ============================================================

required_paper_cols = {
    "Expected Sub Section",
    "Paper Title",
    "System of the paper",
    "Year",
}

required_benchmark_cols = {
    "System",
    "Coreutils", "RandGen", "Contest", "RepoMiner", "Other Utilities", "Malware",
    "ELF", "PE", "Other Binary Format",
    "GCC", "Clang", "MSVC", "Other Compiler",
    "x86", "x86-64", "ARM32", "ARM64", "MIPS32", "Other ISA",
    "Optimization Level", "Debug Info", "Stripped Binary", "Obfuscation",
}


display_labels = {
    # Binary formats
    "ELF": "ELF",
    "PE": "PE",
    "Other Binary Format": "Others",

    # Compilers
    "GCC": "GCC",
    "Clang": "Clang",
    "MSVC": "MSVC",
    "Other Compiler": "Others",

    # ISAs
    "x86": "x86",
    "x86-64": "x86-64",
    "ARM32": "ARM32",
    "ARM64": "ARM64",
    "MIPS32": "MIPS32",
    "Other ISA": "Others",
}


missing_paper_cols = required_paper_cols - set(papers.columns)
missing_benchmark_cols = required_benchmark_cols - set(bench.columns)

if missing_paper_cols:
    raise ValueError(f"Missing columns in {PAPER_FILE}: {missing_paper_cols}")
if missing_benchmark_cols:
    raise ValueError(f"Missing columns in {BENCHMARK_FILE}: {missing_benchmark_cols}")


# ============================================================
# Prepare paper-analysis lookup
# ============================================================

papers["System_clean"] = papers["System of the paper"].apply(clean_text)
papers["PaperTitle_clean"] = papers["Paper Title"].apply(clean_text)
papers["Expected Sub Section"] = papers["Expected Sub Section"].apply(clean_text)
papers["paper_key"] = papers["System_clean"].apply(normalize_key)

# If duplicates exist, keep the first mapping and print them for review.
duplicate_keys = papers[papers.duplicated("paper_key", keep=False)].sort_values("paper_key")
if not duplicate_keys.empty:
    print("\nWARNING: Duplicate system keys found in paper-analysis CSV.")
    print("The first occurrence will be used for merging.\n")
    print(
        duplicate_keys[
            ["paper_key", "System of the paper", "Paper Title", "Expected Sub Section", "Year"]
        ].to_string(index=False)
    )

paper_lookup = (
    papers
    .drop_duplicates("paper_key", keep="first")
    [["paper_key", "Expected Sub Section", "Paper Title", "System of the paper", "Year"]]
    .rename(columns={"Year": "Paper Year"})
)


# ============================================================
# Prepare benchmark table
# ============================================================

bench["System"] = bench["System"].apply(clean_text)
bench["paper_key"] = bench["System"].apply(normalize_key)

# Manual categories only for rows not available in the provided paper-analysis CSV.
# Delete or change these if your master paper-analysis CSV already has these systems.
manual_expected_subsection = {
    "lissom": "4.3 Expression Simplification",
    "rev.ng-c": "3.1 Traditional Decompilation",
    "vedant et al": "4.1 Type Recovery",
}

# Binary-expanded copy for grouped counts.
binary_cols = [
    "Coreutils", "RandGen", "Contest", "RepoMiner", "Other Utilities", "Malware",
    "ELF", "PE", "Other Binary Format",
    "GCC", "Clang", "MSVC", "Other Compiler",
    "x86", "x86-64", "ARM32", "ARM64", "MIPS32", "Other ISA",
    "Debug Info", "Stripped Binary", "Obfuscation",
]

bench_binary = bench.copy()
for col in binary_cols:
    bench_binary[col] = bench_binary[col].apply(to_binary)


# ============================================================
# Merge benchmark table with Expected Sub Section
# ============================================================

df = bench_binary.merge(
    paper_lookup,
    on="paper_key",
    how="left",
    validate="many_to_one"
)

# Fill known manual categories after merge.
for key, subsection in manual_expected_subsection.items():
    mask = df["Expected Sub Section"].isna() & (df["paper_key"] == key)
    df.loc[mask, "Expected Sub Section"] = subsection
    df.loc[mask, "System of the paper"] = df.loc[mask, "System"]
    df.loc[mask, "Paper Title"] = "Manual subsection assignment; system not found in paper-analysis CSV"

unmatched = (
    df[df["Expected Sub Section"].isna()]
    [["System", "paper_key"]]
    .drop_duplicates()
    .sort_values("System")
)
if not unmatched.empty:
    print("\nWARNING: These benchmark System values did not match System of the paper.")
    print("Fix names in one CSV, add aliases in normalize_key(), or add manual_expected_subsection entries.\n")
    print(unmatched.to_string(index=False))

# Drop only rows with no category after both merge and manual assignment.
df = df.dropna(subset=["Expected Sub Section"]).copy()


# ============================================================
# Plot settings
# ============================================================

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "font.size": 50,
    "axes.titlesize": 50,
    "axes.labelsize": 50,
    "xtick.labelsize": 50,
    "ytick.labelsize": 50,
    "legend.fontsize": 38,
    "font.weight": "bold",
})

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

    "4.7 Code Refinement",
    "4.8 Code Summarization",

    "6.1 Correctness Evaluation",
    "6.2 Usability Evaluation",
    "6.3 Readability Evaluation",
]

# ============================================================
# Compact notation
# ============================================================

category_labels = {
    # G1--G4
    "3.1 Traditional Decompilation":
        "G1 Traditional",

    "3.2 Dynamic Decompilation":
        "G2 Dynamic",

    "3.3 Byte-Equivalent Translation Decompilation":
        "G3 Byte-Equivalent",

    "3.4 Neural Decompilation":
        "G4 Neural",

    # T1--T8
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

    # E1--E3
    "6.1 Correctness Evaluation":
        "E1 Correctness",

    "6.2 Usability Evaluation":
        "E2 Usability",

    "6.3 Readability Evaluation":
        "E3 Readability",
}


# ============================================================
# Keep only categories appearing in data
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
    - set(category_order)
)

category_order += extra_categories

for cat in extra_categories:
    category_labels[cat] = cat


# ============================================================
# Conceptual groups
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
    cat: cmap(i % 20)
    for i, cat in enumerate(category_order)
}


# ============================================================
# Aggregation helpers
# ============================================================

def aggregate_by_expected_subsection(data, columns):
    grouped = (
        data.groupby("Expected Sub Section")[columns]
            .sum()
            .reindex(category_order)
            .fillna(0)
    )
    return grouped


def sort_columns_by_total(data):
    return data.loc[:, data.sum(axis=0).sort_values(ascending=False).index]


def get_y_axis_settings(max_count):
    """
    Determine a readable independent y-axis for each panel.
    """
    if max_count <= 0:
        return 2, 1

    headroom = max(
        1,
        int(
            np.ceil(
                max_count * 0.15
            )
        )
    )

    target_max = max_count + headroom

    if target_max <= 6:
        tick_step = 1
    elif target_max <= 12:
        tick_step = 2
    elif target_max <= 25:
        tick_step = 5
    elif target_max <= 50:
        tick_step = 10
    else:
        tick_step = 20

    y_limit = int(
        np.ceil(
            target_max / tick_step
        )
        * tick_step
    )

    return y_limit, tick_step


def stacked_bar(ax, data, title, ylabel, rotation=35):
    """
    Draw a stacked bar chart with taxonomy colors and
    absolute study totals above each bar.
    """
    bottom = np.zeros(
        len(data.columns)
    )

    for category in data.index:
        values = (
            data.loc[category]
            .to_numpy(dtype=float)
        )

        ax.bar(
            np.arange(len(data.columns)),
            values,
            bottom=bottom,
            color=category_colors[category],
            edgecolor="black",
            linewidth=1.1,
            width=0.62,
        )

        bottom += values

    totals = bottom.copy()

    max_count = (
        int(totals.max())
        if len(totals)
        else 1
    )

    y_limit, tick_step = (
        get_y_axis_settings(
            max_count
        )
    )

    ax.set_ylim(
        0,
        y_limit
    )

    ax.set_yticks(
        np.arange(
            0,
            y_limit + tick_step,
            tick_step
        )
    )

    label_offset = (
        y_limit * 0.025
    )

    for xpos, total in enumerate(
        totals
    ):
        if total > 0:
            ax.text(
                xpos,
                total + label_offset,
                f"{int(total)}",
                ha="center",
                va="bottom",
                fontsize=31,
                fontweight="bold",
            )

    ax.set_title(
        title,
        pad=18
    )

    ax.set_ylabel(
        ylabel
    )

    ax.set_xlabel("")

    ax.set_xticks(
        np.arange(
            len(data.columns)
        )
    )

    # ax.set_xticklabels(
    #     data.columns,
    #     rotation=rotation,
    #     ha="right"
    # )
    ax.set_xticklabels(
        [
            display_labels.get(col, col)
            for col in data.columns
        ],
        rotation=rotation,
        ha="right"
    )

    ax.grid(
        True,
        axis="y",
        alpha=0.25
    )

    ax.set_axisbelow(
        True
    )


# ============================================================
# Column groups
# ============================================================

format_cols = [
    "ELF",
    "PE",
    "Other Binary Format",
]

compiler_cols = [
    "GCC",
    "Clang",
    "MSVC",
    "Other Compiler",
]

isa_cols = [
    "x86",
    "x86-64",
    "ARM32",
    "ARM64",
    "MIPS32",
    "Other ISA",
]

obfuscation_cols = [
    "Obfuscation",
]


# ============================================================
# Build grouped tables
# ============================================================

compiler_grouped = sort_columns_by_total(
    aggregate_by_expected_subsection(
        df,
        compiler_cols,
    )
)

format_grouped = sort_columns_by_total(
    aggregate_by_expected_subsection(
        df,
        format_cols,
    )
)

isa_grouped = sort_columns_by_total(
    aggregate_by_expected_subsection(
        df,
        isa_cols,
    )
)

obfuscation_grouped = (
    aggregate_by_expected_subsection(
        df,
        obfuscation_cols,
    )
)


# ============================================================
# Obfuscation techniques
# ============================================================

# Publication-verified obfuscation configurations
obfuscation_mapping = {
    "llm4decompile": ["CFF", "BCF"],
    "stateformer":   ["CFF", "BCF", "SUB"],
    "tygr":          ["CFF", "BCF", "SUB"],
    "symlm":         ["CFF", "BCF", "SUB", "SPLIT"],
    "r2i":           ["CFF", "BCF", "SUB"],
}

obfuscation_techniques = [
    "CFF",
    "BCF",
    "SUB",
    "SPLIT",
]

# Create a separate dataframe for obfuscation analysis
obf_df = df.copy()

# Assign techniques according to the original publications
for technique in obfuscation_techniques:
    obf_df[technique] = obf_df["paper_key"].apply(
        lambda key: int(
            technique in obfuscation_mapping.get(key, [])
        )
    )

# Count each study once per technique
obf_df = (
    obf_df
    .groupby(
        ["paper_key", "Expected Sub Section"],
        as_index=False
    )[obfuscation_techniques]
    .max()
)

# Aggregate by research category
obf_grouped = aggregate_by_expected_subsection(
    obf_df,
    obfuscation_techniques,
)

# Preserve the desired technique order
obf_grouped = obf_grouped[obfuscation_techniques]

print("\nObfuscation distribution:")
print(obf_grouped)

print("\nObfuscation totals:")
print(obf_grouped.sum(axis=0))

# Optimization levels are textual, not binary. Count one study per non-FALSE/non-empty optimization string.
opt_df = bench.merge(
    df[["System", "paper_key", "Expected Sub Section"]].drop_duplicates(),
    on=["System", "paper_key"],
    how="inner"
)
opt_df["Optimization Level"] = opt_df["Optimization Level"].apply(clean_text)
opt_df = opt_df[
    (opt_df["Optimization Level"] != "") &
    (opt_df["Optimization Level"].str.upper() != "FALSE")
].copy()

opt_counts = (
    opt_df.groupby(["Optimization Level", "Expected Sub Section"])
          .size()
          .unstack(fill_value=0)
)
for cat in category_order:
    if cat not in opt_counts.columns:
        opt_counts[cat] = 0
opt_grouped = opt_counts[category_order].T
opt_grouped = sort_columns_by_total(opt_grouped)


# ============================================================
# Plotting
# ============================================================

fig, axes = plt.subplots(
    1,
    5,
    figsize=(78, 22),
    sharey=False,
)

# Order follows the major binary-generation configuration choices:
# compiler -> binary format -> ISA -> optimization -> obfuscation.

stacked_bar(
    axes[0],
    compiler_grouped,
    "(a) Compiler Types",
    "Number of Studies",
    rotation=35,
)

stacked_bar(
    axes[1],
    format_grouped,
    "(b) Binary Formats",
    "Number of Studies",
    rotation=35,
)

stacked_bar(
    axes[2],
    isa_grouped,
    "(c) ISA Targets",
    "Number of Studies",
    rotation=35,
)

stacked_bar(
    axes[3],
    opt_grouped,
    "(d) Optimization Levels",
    "Number of Studies",
    rotation=45,
)

stacked_bar(
    axes[4],
    obf_grouped,
    "(e) Obfuscation Techniques",
    "Number of Studies",
    rotation=35,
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
            facecolor=category_colors[cat],
            edgecolor="black"
        )
        for cat in categories
    ]


# ============================================================
# Compact G/T/E legends
# ============================================================

# ------------------------------------------------------------
# G1--G4
# ------------------------------------------------------------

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
        0.20,
        0.985
    ),
    ncol=4,
    frameon=False,
    title="Full-Pipeline Generations",
    columnspacing=1.1,
    handletextpad=0.4,
)

plt.setp(
    generation_legend.get_title(),
    fontsize=40,
    fontweight="bold"
)


# ------------------------------------------------------------
# E1--E3
# ------------------------------------------------------------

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
        0.82,
        0.985
    ),
    ncol=3,
    frameon=False,
    title="Evaluation Objectives",
    columnspacing=1.1,
    handletextpad=0.4,
)

plt.setp(
    evaluation_legend.get_title(),
    fontsize=40,
    fontweight="bold"
)


# ------------------------------------------------------------
# T1--T8
# ------------------------------------------------------------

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
        0.875
    ),
    ncol=4,
    frameon=False,
    title="Decompilation Tasks",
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
        0.73
    ]
)

plt.subplots_adjust(
    wspace=0.20
)


# ============================================================
# Save figure
# ============================================================

plt.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ============================================================
# Save debug CSV
# ============================================================

df.to_csv(
    DEBUG_FILE,
    index=False
)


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