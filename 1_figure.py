import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import re


# ============================================================
# Input / output
# ============================================================

# This is now the ONLY input file.
# It already contains the manually checked/fixed mappings.
INPUT_FILE = "1_merged_platform_with_expected_subsection.csv"

OUTPUT_FILE = "1_tool_popularity_by_expected_subsection.pdf"


# ============================================================
# Basic cleanup only
# ============================================================

def clean_text(x):
    """Remove extra whitespace without changing mappings."""
    if pd.isna(x):
        return ""

    x = str(x).strip()
    x = re.sub(r"\s+", " ", x)

    return x


# ============================================================
# Load final fixed dataset
# ============================================================

df = pd.read_csv(INPUT_FILE)

df.columns = df.columns.str.strip()


# ============================================================
# Validate required columns
# ============================================================

required_cols = {
    "Subsection",
    "Paper Name",
    "Year",
    "ToolsUsed_display",
    "Expected Sub Section",
    "paper_key",
}

missing_cols = required_cols - set(df.columns)

if missing_cols:
    raise ValueError(
        f"Missing required columns in {INPUT_FILE}: "
        f"{missing_cols}"
    )


# ============================================================
# Clean text fields
# ============================================================

text_columns = [
    "Subsection",
    "Paper Name",
    "ToolsUsed_display",
    "Expected Sub Section",
    "paper_key",
]

for col in text_columns:
    df[col] = df[col].apply(clean_text)

# ============================================================
# Normalize legacy taxonomy labels to the CURRENT manuscript
# ============================================================
#
# Current taxonomy:
#   T7 = Code Refinement
#   T8 = Code Summarization
#   E1--E3 are in RQ3 / Section 5
#
# This keeps the script compatible if the fixed CSV still
# contains labels from an earlier manuscript numbering.
# ============================================================

taxonomy_aliases = {
    "4.7 Code Summarization": "4.8 Code Summarization",
    "4.8 Code Refinement": "4.7 Code Refinement",
    "6.1 Correctness Evaluation": "5.1 Correctness Evaluation",
    "6.2 Usability Evaluation": "5.2 Usability Evaluation",
    "6.3 Readability Evaluation": "5.3 Readability Evaluation",
}

df["Expected Sub Section"] = (
    df["Expected Sub Section"]
    .replace(taxonomy_aliases)
)


# ============================================================
# Remove invalid / empty rows
# ============================================================

df = df[
    (df["Subsection"] != "")
    & (df["ToolsUsed_display"] != "")
    & (df["Expected Sub Section"] != "")
    & (df["paper_key"] != "")
].copy()


# ============================================================
# Remove duplicate paper-tool relationships
# ============================================================
#
# Important:
# The figure reports NUMBER OF STUDIES using each tool,
# not number of CSV rows.
#
# Therefore, one paper/tool/category relationship is counted
# only once.
# ============================================================

df = df.drop_duplicates(
    subset=[
        "paper_key",
        "Subsection",
        "ToolsUsed_display",
        "Expected Sub Section",
    ]
)


# ============================================================
# Plot settings
# ============================================================

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],

    "font.size": 48,

    "axes.titlesize": 48,
    "axes.labelsize": 48,

    "xtick.labelsize": 44,
    "ytick.labelsize": 42,

    "legend.fontsize": 36,

    "font.weight": "bold",
})


# ============================================================
# Taxonomy category order
# ============================================================

expected_order = [

    # G1--G4
    "3.1 Traditional Decompilation",
    "3.2 Dynamic Decompilation",
    "3.3 Byte-Equivalent Translation Decompilation",
    "3.4 Neural Decompilation",

    # T1--T8
    "4.1 Type Recovery",
    "4.2 Control-Flow Structuring",
    "4.3 Expression Simplification",
    "4.4 Compiler Idiom Recovery",
    "4.5 Function Name Recovery",
    "4.6 Variable Name Recovery",
    "4.7 Code Refinement",
    "4.8 Code Summarization",

    # E1--E3
    "5.1 Correctness Evaluation",
    "5.2 Usability Evaluation",
    "5.3 Readability Evaluation",
]


# ============================================================
# Compact labels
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
    "5.1 Correctness Evaluation":
        "E1 Correctness",

    "5.2 Usability Evaluation":
        "E2 Usability",

    "5.3 Readability Evaluation":
        "E3 Readability",
}


# ============================================================
# Keep only categories appearing in fixed data
# ============================================================

existing_categories = set(
    df["Expected Sub Section"]
)

category_order = [
    cat
    for cat in expected_order
    if cat in existing_categories
]


# Include unexpected categories if any exist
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
    "5.1 Correctness Evaluation",
    "5.2 Usability Evaluation",
    "5.3 Readability Evaluation",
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

cmap = plt.get_cmap("tab20")

category_colors = {
    cat: cmap(i % 20)
    for i, cat in enumerate(category_order)
}


# ============================================================
# Count UNIQUE studies
# ============================================================
#
# No merging or cross-analysis occurs here.
#
# For each:
#
#   platform type
#   + tool
#   + taxonomy section
#
# count the number of UNIQUE papers.
# ============================================================

grouped = (
    df
    .groupby(
        [
            "Subsection",
            "ToolsUsed_display",
            "Expected Sub Section",
        ]
    )
    .agg(
        Count=("paper_key", "nunique")
    )
    .reset_index()
)


# ============================================================
# Panels
# ============================================================

subsections = [
    "Disassemblers",
    "Binary Lifters",
    "Parsers",
    "Solvers",
    "Decompilers",
    "Tracers & Emulators",
]


panel_titles = [
    "Disassemblers",
    "Lifters",
    "Parsers",
    "Solvers",
    "Decompilers",
    "Tracers / Emulators",
]


subplot_labels = [
    "(a)",
    "(b)",
    "(c)",
    "(d)",
    "(e)",
    "(f)",
]


# ============================================================
# Dynamic y-axis helper
# ============================================================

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


# ============================================================
# Create figure
# ============================================================

fig, axes = plt.subplots(
    1,
    len(subsections),

    figsize=(85, 23),

    sharey=False,
)


# ============================================================
# Draw panels
# ============================================================

for i, (
    ax,
    section,
    panel_title
) in enumerate(
    zip(
        axes,
        subsections,
        panel_titles
    )
):

    sub_df = grouped[
        grouped["Subsection"] == section
    ].copy()


    # --------------------------------------------------------
    # Pivot table
    # --------------------------------------------------------

    pivot_df = (
        sub_df
        .pivot_table(
            index="ToolsUsed_display",

            columns="Expected Sub Section",

            values="Count",

            aggfunc="sum",

            fill_value=0,
        )
    )


    # --------------------------------------------------------
    # Ensure all taxonomy categories exist
    # --------------------------------------------------------

    for cat in category_order:

        if cat not in pivot_df.columns:
            pivot_df[cat] = 0


    pivot_df = pivot_df[
        category_order
    ]


    # --------------------------------------------------------
    # Remove tools with zero total count
    # --------------------------------------------------------

    if not pivot_df.empty:

        pivot_df = pivot_df[
            pivot_df.sum(axis=1) > 0
        ]


    # --------------------------------------------------------
    # Sort most used -> least used
    # --------------------------------------------------------

    if not pivot_df.empty:

        total_counts = (
            pivot_df
            .sum(axis=1)
            .sort_values(
                ascending=False
            )
        )

        pivot_df = pivot_df.loc[
            total_counts.index
        ]


    # --------------------------------------------------------
    # Draw stacked bars
    # --------------------------------------------------------

    if not pivot_df.empty:

        pivot_df.plot(
            kind="bar",

            stacked=True,

            ax=ax,

            color=[
                category_colors[cat]
                for cat in pivot_df.columns
            ],

            edgecolor="black",

            linewidth=1.1,

            width=0.62,

            legend=False,
        )


    # --------------------------------------------------------
    # Totals
    # --------------------------------------------------------

    if not pivot_df.empty:

        totals = (
            pivot_df
            .sum(axis=1)
        )

        max_count = int(
            totals.max()
        )

    else:

        totals = pd.Series(
            dtype=float
        )

        max_count = 1


    # --------------------------------------------------------
    # Independent y-axis
    # --------------------------------------------------------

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


    # --------------------------------------------------------
    # Absolute totals above bars
    # --------------------------------------------------------

    label_offset = (
        y_limit * 0.025
    )

    for xpos, total in enumerate(
        totals
    ):

        ax.text(
            xpos,

            total + label_offset,

            f"{int(total)}",

            ha="center",

            va="bottom",

            fontsize=31,

            fontweight="bold",
        )


    # --------------------------------------------------------
    # Panel title
    # --------------------------------------------------------

    ax.set_title(
        f"{subplot_labels[i]} {panel_title}",
        pad=18
    )

    ax.set_xlabel("")


    # --------------------------------------------------------
    # Show y-label only once
    # --------------------------------------------------------

    if i == 0:

        ax.set_ylabel(
            "Number of Studies"
        )

    else:

        ax.set_ylabel("")


    # --------------------------------------------------------
    # Tool labels
    # --------------------------------------------------------

    if not pivot_df.empty:

        ax.set_xticks(
            np.arange(
                len(pivot_df.index)
            )
        )

        ax.set_xticklabels(
            pivot_df.index,

            rotation=45,

            ha="right"
        )


    # --------------------------------------------------------
    # Grid
    # --------------------------------------------------------

    ax.grid(
        True,

        axis="y",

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

            facecolor=category_colors[cat],

            edgecolor="black"
        )

        for cat in categories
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
    wspace=0.22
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


print(
    f"\nLoaded fixed dataset: {INPUT_FILE}"
)

print(
    f"Unique studies represented: "
    f"{df['paper_key'].nunique()}"
)

print(
    f"Saved figure to: {OUTPUT_FILE}"
)