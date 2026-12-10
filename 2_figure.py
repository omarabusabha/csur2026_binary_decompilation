import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import re


# ============================================================
# Input / output
# ============================================================

INPUT_FILE = "2_merged_ml_model_expected_subsection.csv"
OUTPUT_FILE = "2_model_analysis.pdf"


# ============================================================
# Basic cleanup
# ============================================================

def clean_text(x):
    if pd.isna(x):
        return ""

    x = str(x).strip()
    x = re.sub(r"\s+", " ", x)

    return x


# ============================================================
# Load FIXED dataset
# ============================================================

df = pd.read_csv(INPUT_FILE)
df.columns = df.columns.str.strip()


# ============================================================
# Validate required columns
# ============================================================

required_cols = {
    "Tool",
    "Model Type",
    "Hidden Size",
    "Model Category",
    "Architecture",
    "Token Length",
    "paper_key",
    "System of the paper",
    "Expected Sub Section",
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
    "Tool",
    "Model Type",
    "Hidden Size",
    "Model Category",
    "Architecture",
    "paper_key",
    "System of the paper",
    "Expected Sub Section",
]

for column in text_columns:
    df[column] = df[column].apply(clean_text)


# ============================================================
# Normalize presentation labels
# ============================================================
#
# These transformations ONLY normalize equivalent spellings.
# They do not change taxonomy assignments.
# ============================================================

architecture_aliases = {
    "Decoder-Only": "Decoder-only",
    "decoder-only": "Decoder-only",
    "Decoder-only": "Decoder-only",

    "Encoder-Only": "Encoder-only",
    "encoder-only": "Encoder-only",
    "Encoder-only": "Encoder-only",

    "Encoder-decoder": "Encoder-Decoder",
    "encoder-decoder": "Encoder-Decoder",
    "Encoder-Decoder": "Encoder-Decoder",

    "Non-neural": "Non-Neural",
    "non-neural": "Non-Neural",
    "Non-Neural": "Non-Neural",

    "Hybrid": "Hybrid",
}

df["Architecture"] = (
    df["Architecture"]
    .replace(architecture_aliases)
)


model_category_aliases = {
    "generative": "Generative",
    "Generative": "Generative",

    "discriminative": "Discriminative",
    "Discriminative": "Discriminative",

    "hybrid": "Hybrid",
    "Hybrid": "Hybrid",
}

df["Model Category"] = (
    df["Model Category"]
    .replace(model_category_aliases)
)


model_type_aliases = {
    "transformer": "Transformer",
    "Transformer": "Transformer",

    "llm": "LLM",
    "LLM": "LLM",

    "gnn": "GNN",
    "GNN": "GNN",

    "rnn": "RNN",
    "RNN": "RNN",

    "hybrid": "Hybrid",
    "Hybrid": "Hybrid",

    "classical ml": "Classical ML",
    "Classical ML": "Classical ML",

    "tree-based": "Tree-based",
    "Tree-based": "Tree-based",

    "fsm-based": "FSM-based",
    "FSM-based": "FSM-based",

    "statistical mt": "Statistical MT",
    "Statistical MT": "Statistical MT",
}

df["Model Type"] = (
    df["Model Type"]
    .replace(model_type_aliases)
)


# ============================================================
# Normalize tool/system display
# ============================================================

df["Tool"] = df["Tool"].replace({
    "typeforge": "TypeForge",
    "Typeforge": "TypeForge",
})


# ============================================================
# Convert Token Length directly
# ============================================================
#
# The fixed file already contains Token Length.
# Do NOT derive it again from Hidden Size.
# ============================================================

df["Token Length"] = pd.to_numeric(
    df["Token Length"],
    errors="coerce"
)


# ============================================================
# Remove invalid rows
# ============================================================

df = df[
    (df["paper_key"] != "")
    & (df["Expected Sub Section"] != "")
    & (df["Model Type"] != "")
    & (df["Model Category"] != "")
    & (df["Architecture"] != "")
].copy()


# ============================================================
# Remove duplicate study/model records
# ============================================================
#
# One paper should contribute only once to the same
# model family/category/architecture/taxonomy combination.
# ============================================================

df = df.drop_duplicates(
    subset=[
        "paper_key",
        "Model Type",
        "Model Category",
        "Architecture",
        "Expected Sub Section",
    ]
)


# ============================================================
# Verify TypeForge
# ============================================================

typeforge_df = df[
    df["paper_key"].str.lower() == "typeforge"
].copy()

if typeforge_df.empty:

    print(
        "\nWARNING: TypeForge is NOT present "
        "in the fixed dataset."
    )

else:

    print(
        "\nTypeForge configuration used in figure:"
    )

    print(
        typeforge_df[
            [
                "Tool",
                "Model Type",
                "Model Category",
                "Architecture",
                "Token Length",
                "Expected Sub Section",
            ]
        ].to_string(index=False)
    )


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

    "legend.fontsize": 42,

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

    # Current manuscript mapping
    "4.7 Code Refinement",
    "4.8 Code Summarization",
]


# ============================================================
# Keep only categories appearing in fixed data
# ============================================================

existing_categories = set(
    df["Expected Sub Section"]
)

category_order = [
    category
    for category in expected_order
    if category in existing_categories
]

extra_categories = sorted(
    existing_categories
    - set(category_order)
)

category_order += extra_categories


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
}

for category in extra_categories:
    category_labels[category] = category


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


# ============================================================
# Colors
# ============================================================

cmap = plt.get_cmap("tab20")

category_colors = {
    category: cmap(i % 20)
    for i, category in enumerate(category_order)
}


# ============================================================
# Panel configuration
# ============================================================

model_categories = [
    "Discriminative",
    "Generative",
]

model_panel_titles = [
    "Discriminative Models",
    "Generative Models",
]

subplot_labels = [
    "(a)",
    "(b)",
    "(c)",
    "(d)",
]


architecture_order = [
    "Non-Neural",
    "Encoder-only",
    "Decoder-only",
    "Encoder-Decoder",
    "Hybrid",
]


# ============================================================
# Create figure
# ============================================================

fig, axes = plt.subplots(
    1,
    4,
    figsize=(76, 20),
)


# ============================================================
# Panels (a) and (b)
# ============================================================

for i, (
    model_category,
    panel_title,
) in enumerate(
    zip(
        model_categories,
        model_panel_titles,
    )
):

    ax = axes[i]

    sub_df = df[
        df["Model Category"] == model_category
    ].copy()


    # --------------------------------------------------------
    # Order model types by number of unique studies
    # --------------------------------------------------------

    visible_model_types = (
        sub_df
        .groupby("Model Type")["paper_key"]
        .nunique()
        .sort_values(ascending=False)
        .index
        .tolist()
    )


    bottoms = {
        model_type: 0
        for model_type in visible_model_types
    }


    # --------------------------------------------------------
    # Draw stacked taxonomy categories
    # --------------------------------------------------------

    for category in category_order:

        category_df = sub_df[
            sub_df["Expected Sub Section"] == category
        ]


        counts = (
            category_df
            .groupby("Model Type")["paper_key"]
            .nunique()
        )


        for model_idx, model_type in enumerate(
            visible_model_types
        ):

            value = int(
                counts.get(
                    model_type,
                    0
                )
            )


            if value > 0:

                ax.bar(
                    model_idx,
                    value,

                    bottom=bottoms[
                        model_type
                    ],

                    color=category_colors[
                        category
                    ],

                    edgecolor="black",

                    width=0.5,
                )


                bottoms[
                    model_type
                ] += value


    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_title(
        f"{subplot_labels[i]} {panel_title}"
    )

    ax.set_ylabel(
        "Number of Studies"
    )

    ax.set_xticks(
        range(
            len(
                visible_model_types
            )
        )
    )

    ax.set_xticklabels(
        visible_model_types,
        rotation=30,
        ha="right",
    )

    ax.grid(
        True,
        axis="y",
        alpha=0.25,
    )

    ax.set_axisbelow(True)


    max_y = (
        max(
            bottoms.values()
        )
        if bottoms
        else 1
    )


    ax.set_ylim(
        0,
        max_y + 2,
    )


    # --------------------------------------------------------
    # Total above each bar
    # --------------------------------------------------------

    label_offset = max(
        0.15,
        (max_y + 2) * 0.025
    )


    for xpos, model_type in enumerate(
        visible_model_types
    ):

        total = bottoms[
            model_type
        ]

        ax.text(
            xpos,
            total + label_offset,

            f"{int(total)}",

            ha="center",
            va="bottom",

            fontsize=31,
            fontweight="bold",
        )


    # Dynamic y-tick step
    tick_step = (
        1
        if max_y <= 8
        else 2
    )

    ax.set_yticks(
        range(
            0,
            max_y + 3,
            tick_step,
        )
    )


# ============================================================
# Panel (c): Model architectures
# ============================================================

architecture_counts = (
    df
    .groupby("Architecture")["paper_key"]
    .nunique()
    .reindex(
        architecture_order
    )
    .fillna(0)
)


# Remove unused architecture categories
architecture_counts = (
    architecture_counts[
        architecture_counts > 0
    ]
    .sort_values(
        ascending=False
    )
)


sorted_architectures = (
    architecture_counts
    .index
    .tolist()
)


architecture_bottoms = {
    architecture: 0
    for architecture in sorted_architectures
}


for category in category_order:

    category_df = df[
        df["Expected Sub Section"]
        == category
    ]


    counts = (
        category_df
        .groupby("Architecture")["paper_key"]
        .nunique()
        .reindex(
            sorted_architectures
        )
        .fillna(0)
    )


    for architecture in sorted_architectures:

        value = int(
            counts[
                architecture
            ]
        )


        if value > 0:

            xpos = (
                sorted_architectures
                .index(
                    architecture
                )
            )


            axes[2].bar(
                xpos,
                value,

                bottom=architecture_bottoms[
                    architecture
                ],

                color=category_colors[
                    category
                ],

                edgecolor="black",

                width=0.45,
            )


            architecture_bottoms[
                architecture
            ] += value


axes[2].set_title(
    f"{subplot_labels[2]} Model Architectures"
)


axes[2].set_xticks(
    range(
        len(
            sorted_architectures
        )
    )
)


axes[2].set_xticklabels(
    sorted_architectures,
    rotation=30,
    ha="right",
)


axes[2].set_ylabel(
    "Number of Studies"
)


axes[2].grid(
    True,
    axis="y",
    alpha=0.25,
)

axes[2].set_axisbelow(True)


max_architecture_y = (
    max(
        architecture_bottoms.values()
    )
    if architecture_bottoms
    else 1
)


axes[2].set_ylim(
    0,
    max_architecture_y + 2,
)


# ============================================================
# Architecture totals
# ============================================================

architecture_label_offset = max(
    0.15,
    (max_architecture_y + 2)
    * 0.025,
)


for xpos, architecture in enumerate(
    sorted_architectures
):

    total = architecture_bottoms[
        architecture
    ]

    axes[2].text(
        xpos,
        total + architecture_label_offset,

        f"{int(total)}",

        ha="center",
        va="bottom",

        fontsize=31,
        fontweight="bold",
    )


architecture_tick_step = (
    1
    if max_architecture_y <= 8
    else 2
)


axes[2].set_yticks(
    range(
        0,
        max_architecture_y + 3,
        architecture_tick_step,
    )
)


# ============================================================
# Panel (d): Input-length constraints
# ============================================================

token_df = (
    df
    .dropna(
        subset=[
            "Token Length"
        ]
    )
    .drop_duplicates(
        subset=[
            "paper_key"
        ]
    )
    .copy()
)


# ============================================================
# Token-length ranges
# ============================================================
#
# TypeForge = 128K -> >8K
# ============================================================

token_bins = [
    0,
    512,
    1024,
    2048,
    4096,
    8192,
    # 128.000,
    # float("inf"),
]


token_labels = [
    "≤512",
    "513–1K",
    "1K–2K",
    "2K–4K",
    "4K–8K",
    # ">8K",
]


token_df["Token Range"] = pd.cut(
    token_df["Token Length"],

    bins=token_bins,

    labels=token_labels,

    include_lowest=True,

    right=True,
)


# ============================================================
# Verify TypeForge token range
# ============================================================

typeforge_token = token_df[
    token_df["paper_key"].str.lower()
    == "typeforge"
]

if not typeforge_token.empty:

    print(
        "\nTypeForge token range:"
    )

    print(
        typeforge_token[
            [
                "Tool",
                "Token Length",
                "Token Range",
            ]
        ].to_string(index=False)
    )


# ============================================================
# Count unique studies by token range
# ============================================================

token_grouped = (
    token_df
    .groupby(
        [
            "Token Range",
            "Expected Sub Section",
        ],
        observed=False,
    )
    .agg(
        Count=(
            "paper_key",
            "nunique"
        )
    )
    .reset_index()
)


# ============================================================
# Pivot token ranges
# ============================================================

token_pivot = (
    token_grouped
    .pivot_table(
        index="Token Range",

        columns="Expected Sub Section",

        values="Count",

        aggfunc="sum",

        fill_value=0,

        observed=False,
    )
    .reindex(
        token_labels
    )
)


for category in category_order:

    if category not in token_pivot.columns:

        token_pivot[
            category
        ] = 0


token_pivot = token_pivot[
    category_order
]


# ============================================================
# Draw token bars
# ============================================================

token_bottoms = np.zeros(
    len(token_pivot),
    dtype=float,
)


for category in category_order:

    values = (
        token_pivot[
            category
        ]
        .to_numpy(
            dtype=float
        )
    )


    axes[3].bar(
        range(
            len(token_pivot)
        ),

        values,

        bottom=token_bottoms,

        color=category_colors[
            category
        ],

        edgecolor="black",

        width=0.6,
    )


    token_bottoms += values


# ============================================================
# Token axis
# ============================================================

axes[3].set_title(
    f"{subplot_labels[3]} Input-Length Constraints"
)


axes[3].set_ylabel(
    "Number of Studies"
)


axes[3].set_xticks(
    range(
        len(token_labels)
    )
)


axes[3].set_xticklabels(
    token_labels,
    rotation=30,
    ha="right",
)


axes[3].grid(
    True,
    axis="y",
    alpha=0.25,
)

axes[3].set_axisbelow(True)


# ============================================================
# Token totals
# ============================================================

token_totals = (
    token_pivot
    .sum(axis=1)
)


if not token_totals.empty:

    max_token_count = int(
        token_totals.max()
    )


    token_headroom = max(
        2,
        max_token_count * 0.15,
    )


    axes[3].set_ylim(
        0,
        max_token_count
        + token_headroom,
    )


    token_label_offset = max(
        0.15,
        max_token_count * 0.025,
    )


    for xpos, total in enumerate(
        token_totals
    ):

        if total > 0:

            axes[3].text(
                xpos,

                total
                + token_label_offset,

                f"{int(total)}",

                ha="center",
                va="bottom",

                fontsize=31,
                fontweight="bold",
            )


    token_tick_step = (
        1
        if max_token_count <= 8
        else 2
    )


    axes[3].set_yticks(
        range(
            0,
            int(
                np.ceil(
                    max_token_count
                    + token_headroom
                )
            ) + 1,
            token_tick_step,
        )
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

            facecolor=category_colors[
                category
            ],

            edgecolor="black",
        )

        for category in categories
    ]


# ============================================================
# Full-Pipeline Generations legend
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
        0.25,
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
# Decompilation Tasks legend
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
        0.72,
        0.985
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
        0.80,
    ]
)


plt.subplots_adjust(
    wspace=0.24
)


# ============================================================
# Save
# ============================================================

plt.savefig(
    OUTPUT_FILE,

    dpi=300,

    bbox_inches="tight",
)


plt.show()


# ============================================================
# Report
# ============================================================

print(
    f"\nLoaded fixed dataset: "
    f"{INPUT_FILE}"
)

print(
    f"Unique studies: "
    f"{df['paper_key'].nunique()}"
)

print(
    f"Saved figure to: "
    f"{OUTPUT_FILE}"
)