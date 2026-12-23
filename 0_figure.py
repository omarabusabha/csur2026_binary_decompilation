import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['DejaVu Serif'],
    # 'font.serif': ['Times New Roman'],
    'font.size': 60,
    'axes.titlesize': 60,
    'axes.labelsize': 70,
    'xtick.labelsize': 60,
    'ytick.labelsize': 60,
    'legend.fontsize': 60,
    'font.weight': 'bold'
})


# Load the CSV
df = pd.read_csv("0_paper_analysis_26_final.csv")


# --- Prepare Data 1: Yearly Journal vs Conference vs PhD dissertation ---

df_year = df[['Year', 'Type']].dropna().copy()

# Normalize PhD dissertation label only
df_year['Type'] = df_year['Type'].replace({
    'PhD Thesis': 'PhD dissertation',
    'PhD thesis': 'PhD dissertation',
    'PhD Dissertation': 'PhD dissertation',
    'PhD dissertation': 'PhD dissertation',
    'journal': 'Journal',
    'conference': 'Conference'
})

df_year_counts = df_year.groupby(['Year', 'Type']).size().unstack(fill_value=0)

# Make sure all expected columns exist
for col in ['Journal', 'Conference', 'PhD dissertation']:
    if col not in df_year_counts.columns:
        df_year_counts[col] = 0

# Keep the same order for stacked bars and legend
df_year_counts = df_year_counts[['Journal', 'Conference', 'PhD dissertation']]

# === Add total column for trend line ===
df_year_counts['Total'] = df_year_counts.sum(axis=1)


# --- Prepare Data 2: Venue frequency ---

df_venue = df['Conference Title (Long)'].dropna()
df_venue_counts = df_venue.value_counts()
df_venue_filtered = df_venue_counts[df_venue_counts > 1].sort_values(ascending=True)


# Mapping of long names to short names
short_names = {
    "ACM Joint European Software Engineering Conference and Symposium": "ACM Joint ESEC/FSE",
    "ACM SIGSOFT International Symposium on Software Testing and Analysis": "ACM SIGSOFT ISSTA"
}


# Apply short names
df_venue_filtered.rename(index=short_names, inplace=True)



# --- Plotting ---

fig, (ax1, ax2) = plt.subplots(
    1,
    2,
    figsize=(80, 20),
    gridspec_kw={'width_ratios': [1, 1.3]},
    constrained_layout=True
)


# === Subplot 1: Journal vs Conference vs PhD dissertation per Year ===

colors = ['lightblue', 'royalblue', 'orange']

df_year_counts[['Journal', 'Conference', 'PhD dissertation']].plot(
    kind='bar',
    stacked=True,
    ax=ax1,
    color=colors,
    edgecolor='black'
)


ax1.set_xlabel("Year")
ax1.set_ylabel("Number of Studies")


# === Trend line ===

years = df_year_counts.index.astype(int).values
bar_positions = np.arange(len(years))

# 2nd-degree polynomial fit
z = np.polyfit(bar_positions, df_year_counts['Total'].values, 2)
p = np.poly1d(z)

ax1.plot(
    bar_positions,
    p(bar_positions),
    'k--',
    linewidth=2.5
)


# === X-axis label fix ===

ax1.set_xticks(range(len(df_year_counts.index)))
ax1.set_xticklabels(df_year_counts.index.astype(int), ha='right')


fig.text(
    0.15,
    -0.04,
    "(a) Distribution of selected studies per year",
    ha='center'
)


# === Legend fix: 2 columns and exclude legend from layout calculation ===

leg = ax1.legend(
    loc='upper center',
    bbox_to_anchor=(0.5, 1.22),
    ncol=2,
    frameon=False,
    columnspacing=1.0,
    handletextpad=0.5,
)

# leg.set_in_layout(False)


ax1.grid(axis='y', linestyle='--', linewidth=1)


# === Subplot 2: Venue Frequencies ===

bars = ax2.barh(
    df_venue_filtered.index,
    df_venue_filtered.values,
    color="royalblue",
    edgecolor='black'
)


for bar in bars:
    width = bar.get_width()
    ax2.text(
        width + 0.2,
        bar.get_y() + bar.get_height() / 2,
        f"{int(width)}",
        va='center',
        ha='left'
    )


ax2.set_xlabel("Number of Studies")

fig.text(
    0.70,
    -0.047,
    "(b) Distribution of selected studies over venues (with more than one publication)",
    ha='center'
)

ax2.set_ylabel("Venue")
ax2.grid(axis='x', linestyle='--', linewidth=1)

ax2.set_xlim(0, 10)
ax2.set_xticks(np.arange(0, 11, 2))


plt.savefig("0_timeline_and_distribution_conferences.png", dpi=600)

plt.show()