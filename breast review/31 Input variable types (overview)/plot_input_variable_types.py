"""
Breast review – how many studies used each type of input variable.

Reads the "Final Table" sheet of Data_Extraction.xlsx. A study counts as using a
type when its column (e.g. "Imaging Input Variables") lists at least one
variable, i.e. the cell is not "NR" or blank. A study can use several types,
so the bars add up to more than the number of studies.

Usage:
    python plot_input_variable_types.py Data_Extraction.xlsx
"""
import sys

import matplotlib.pyplot as plt
import pandas as pd

# ---- Settings -------------------------------------------------------------
FILE = sys.argv[1] if len(sys.argv) > 1 else "Data_Extraction.xlsx"
SHEET = "Final Table"
OUTPUT = "input_variable_types.png"

# column in the table -> label on the chart
TYPES = {
    "Demographic Input Variables": "Demographic",
    "Clinical Input Variables": "Clinical",
    "Operative Input Variables": "Operative",
    "Imaging Input Variables": "Imaging",
    "Pathological Input Variables": "Pathological",
    "Treatment-related Input Variables": "Treatment-related",
    "Patient-reported Input Variables": "Patient-reported",
    "Other Input Variables": "Other",
}

# ---- Load and count -------------------------------------------------------
df = pd.read_excel(FILE, sheet_name=SHEET)
df = df[df["Title"].notna()]                     # keep rows that are real studies
n_studies = len(df)


def uses_type(value):
    return pd.notna(value) and str(value).strip() not in ("", "NR")


counts = pd.Series({label: int(df[col].apply(uses_type).sum()) for col, label in TYPES.items()})
counts = counts.sort_values(ascending=False, kind="stable")

types_per_study = sum(df[col].apply(uses_type) for col in TYPES)
print(f"Studies: {n_studies}")
print(counts.to_string())
print(f"Types used per study: median {types_per_study.median():.0f}, "
      f"range {types_per_study.min()}–{types_per_study.max()}")

# ---- Plot -----------------------------------------------------------------
BAR = "#2a78d6"
INK = "#0b0b0b"
INK_2 = "#52514e"
GRID = "#e4e3df"

fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
y = range(len(counts))
bars = ax.barh(list(y), counts.values, color=BAR, height=0.65, zorder=3)
ax.set_yticks(list(y))
ax.set_yticklabels(counts.index, fontsize=10.5, color=INK)
ax.invert_yaxis()
for bar, v in zip(bars, counts.values):
    ax.text(bar.get_width() + n_studies * 0.01, bar.get_y() + bar.get_height() / 2,
            f"{v} ({v / n_studies:.0%})", ha="left", va="center", fontsize=10, color=INK)

ax.set_xlabel("Number of studies", color=INK_2)
ax.set_xlim(0, n_studies * 1.12)
ax.xaxis.get_major_locator().set_params(integer=True)
ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
for side in ("top", "right", "bottom"):
    ax.spines[side].set_visible(False)
ax.spines["left"].set_color(INK_2)
ax.tick_params(colors=INK_2, length=0)

ax.set_title("Types of input variable used by the models", fontsize=13, color=INK, loc="left", pad=22)
ax.annotate(f"n = {n_studies} studies · a study can use more than one type",
            xy=(0, 1), xycoords="axes fraction", xytext=(0, 6), textcoords="offset points",
            fontsize=9.5, color=INK_2, ha="left", va="bottom")

plt.tight_layout()
plt.savefig(OUTPUT, bbox_inches="tight")
print(f"Saved chart to {OUTPUT}")
plt.show()
