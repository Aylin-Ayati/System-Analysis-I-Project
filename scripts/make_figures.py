"""Regenerate the English figures and the summary table in results/.

Run from the repository root:  python scripts/make_figures.py
Requires: numpy, pandas, matplotlib.
"""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from vensim_sim import Model

M, OUT = ROOT / "model", ROOT / "results"
OUT.mkdir(exist_ok=True)

# Persian variable names used inside the .mdl files -> English labels
SL, RI = "سطح خدمت", "شاخص تاب‌آوری"
INV, RAW, CAP = "موجودی واکسن", "موجودی مواد اولیه", "ظرفیت تولید واکسن"
RES, CUM, SHORT = "ذخایر استراتژیک", "کمبود تجمعی", "کمبود واکسن"
DEM, PROD = "تقاضای واکسن", "نرخ تولید واکسن"

FILES = {
    "1. Baseline": "01_scenario1_baseline.mdl",
    "2. Supplier diversification": "02_scenario2_supplier_diversity.mdl",
    "3. Strategic reserve": "03_scenario3_strategic_reserve.mdl",
    "4. Capacity expansion": "04_scenario4_capacity_expansion.mdl",
    "5. Agile distribution": "05_scenario5_agile_distribution.mdl",
    "6. Combined policy": "06_scenario6_combined.mdl",
    "7. Dual shock": "11_scenario7_dual_shock.mdl",
}
COL = {"1. Baseline": "#222222", "2. Supplier diversification": "#1f77b4",
       "3. Strategic reserve": "#2ca02c", "4. Capacity expansion": "#d62728",
       "5. Agile distribution": "#ff7f0e", "6. Combined policy": "#9467bd",
       "7. Dual shock": "#8c564b"}

runs = {k: Model(str(M / f)).run() for k, f in FILES.items()}
base = runs["1. Baseline"]

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "figure.dpi": 130})

def shade(ax):
    ax.axvspan(12, 36, color="#f4c7c3", alpha=.35, lw=0)

def save(fig, name):
    fig.tight_layout(rect=[0, 0, 1, .93] if fig._suptitle else None); fig.savefig(OUT / name, dpi=150); plt.close(fig)

# ---- summary table -------------------------------------------------------
rows = []
for k, df in runs.items():
    rows.append({"scenario": k, "min_service_level": round(df[SL].min(), 3),
                 "peak_shortage_dose_per_month": round(df[SHORT].max()),
                 "cumulative_shortage_dose": round(df[CUM].iloc[-1]),
                 "min_resilience_index": round(df[RI].min(), 3)})
pd.DataFrame(rows).to_csv(OUT / "scenario_summary.csv", index=False)

# ---- 1. model structure (schematic) -------------------------------------
fig, ax = plt.subplots(figsize=(11, 6.2)); ax.set_xlim(0, 13.2); ax.set_ylim(0, 7); ax.axis("off")
def box(x, y, w, h, t, fc="#dbe9f6"):
    ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.02", fc=fc, ec="#333", lw=1.4))
    ax.text(x, y, t, ha="center", va="center", fontsize=10, weight="bold")
def cloud(x, y):
    ax.add_patch(Ellipse((x, y), .7, .5, fc="white", ec="#777", ls="--"))
def arrow(a, b, t="", off=(0, .22), color="#333", ls="-", rad=0, fs=8.5):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=color, ls=ls, lw=1.6,
                                 connectionstyle=f"arc3,rad={rad}"))
    if t: ax.text((a[0]+b[0])/2 + off[0], (a[1]+b[1])/2 + off[1], t, ha="center", fontsize=fs, color=color)
cloud(.6, 4.2); cloud(12.0, 4.2); cloud(6.3, 6.4)
box(3, 4.2, 2.2, .9, "Raw material\ninventory"); box(6.3, 4.2, 2.0, .9, "Vaccine\ninventory")
box(6.3, 1.5, 2.2, .9, "Strategic\nreserve", "#d6efd8"); box(3, 6.3, 2.2, .8, "Production\ncapacity", "#fde9c9")
box(12.0, 1.5, 1.7, .9, "Cumulative\nshortage", "#f6d6d6")
arrow((.95, 4.2), (1.9, 4.2), "Raw material\nsupply", (0, -.55))
arrow((4.1, 4.2), (5.3, 4.2), "Production\nrate", (0, -.55))
arrow((7.3, 4.2), (11.6, 4.2), "Distribution to demand", (0, .25))
arrow((6.3, 4.7), (6.3, 6.15), "Spoilage", (.55, 0))
arrow((6.0, 3.75), (6.0, 1.95), "Rebuild", (-.5, 0))
arrow((6.6, 1.95), (6.6, 3.75), "Release", (.5, 0))
arrow((3.6, 5.9), (4.7, 4.3), "capacity limits\nproduction", (1.0, .1), "#b36b00", "--")
arrow((12.0, 3.9), (12.0, 1.95), "Unmet\ndemand", (-.7, 0), "#a33")
box(1.0, 6.3, 1.6, .8, "Disruption\n(months 12-36)", "#f4c7c3")
arrow((1.0, 5.9), (1.4, 4.35), "cuts supply &\nproduction", (-.6, .1), "#a33", "--")
ax.text(6, .3, "Policy levers: supplier diversity (raw material supply), reserve size, capacity expansion, distribution time",
        ha="center", fontsize=8.5, style="italic")
ax.set_title("Model structure: main stocks (boxes) and flows (arrows)", weight="bold")
save(fig, "model_structure.png")

# ---- 2. baseline behaviour ----------------------------------------------
fig, axs = plt.subplots(1, 3, figsize=(13, 3.9))
ax = axs[0]; shade(ax)
ax.plot(base.index, base[INV], label="Vaccine inventory", color="#1f77b4")
ax.plot(base.index, base[RAW], label="Raw material inventory", color="#ff7f0e")
ax.plot(base.index, base[RES], label="Strategic reserve", color="#2ca02c")
ax.set(title="Stocks", xlabel="Month", ylabel="Doses"); ax.legend(fontsize=8)
ax = axs[1]; shade(ax)
ax.plot(base.index, base[SL], label="Service level", color="#1f77b4")
ax.plot(base.index, base[RI], label="Resilience index", color="#9467bd")
ax.set(title="Service level and resilience index", xlabel="Month", ylim=(.4, 1.02)); ax.legend(fontsize=8, loc="lower right")
ax = axs[2]; shade(ax)
ax.plot(base.index, base[SHORT], label="Shortage (doses/month)", color="#d62728")
ax2 = ax.twinx(); ax2.plot(base.index, base[CUM], color="#444", ls="--", label="Cumulative shortage (doses)")
ax2.spines["right"].set_visible(True); ax2.grid(False)
ax.set(title="Shortage", xlabel="Month", ylabel="Doses/month")
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1+h2, l1+l2, fontsize=8, loc="center right")
fig.suptitle("Baseline scenario (shaded = disruption window, months 12-36)", weight="bold", y=.99)
save(fig, "baseline_behavior.png")

# ---- 3. bottleneck -------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 4)); shade(ax)
ax.plot(base.index, base[CAP], label="Production capacity", color="#ff7f0e")
ax.plot(base.index, base[PROD], label="Actual production rate", color="#1f77b4")
ax.set(xlabel="Month", ylabel="Doses/month", title="Baseline: production falls far below capacity during the disruption")
ax.legend(fontsize=9); save(fig, "bottleneck_baseline.png")

# ---- 4. scenario comparison (scenarios 1-6) ------------------------------
fig, axs = plt.subplots(1, 3, figsize=(14, 4.2))
for k, df in runs.items():
    if k.startswith("7"): continue
    lw = 2.4 if k.startswith(("1", "6")) else 1.6
    axs[0].plot(df.index, df[SL], color=COL[k], lw=lw, label=k)
    axs[1].plot(df.index, df[CUM], color=COL[k], lw=lw, label=k)
    axs[2].plot(df.index, df[RI], color=COL[k], lw=lw, label=k)
for ax, t, yl in zip(axs, ["Service level", "Cumulative shortage", "Resilience index"], ["", "Doses", ""]):
    shade(ax); ax.set(title=t, xlabel="Month", ylabel=yl)
axs[0].set_ylim(.78, 1.01); axs[2].set_ylim(.5, 1.02)
axs[0].legend(fontsize=7.5, loc="lower right")
fig.suptitle("Policy scenarios 1-6 compared (shaded = disruption window)", weight="bold", y=.99)
save(fig, "scenario_comparison.png")

# ---- 5. min service level / cumulative shortage bars ---------------------
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
names = [k for k in runs]; short = [k.split(". ")[1] for k in names]
cum = [runs[k][CUM].iloc[-1] / 1000 for k in names]
axs[0].barh(short[::-1], cum[::-1], color=[COL[k] for k in names[::-1]])
for i, v in enumerate(cum[::-1]): axs[0].text(v + 6, i, f"{v:,.0f}k", va="center", fontsize=8)
axs[0].set(title="Cumulative shortage (thousand doses)", xlim=(0, 560)); axs[0].grid(axis="y", alpha=0)
ri = [runs[k][RI].min() for k in names]
axs[1].barh(short[::-1], ri[::-1], color=[COL[k] for k in names[::-1]])
for i, v in enumerate(ri[::-1]): axs[1].text(v + .01, i, f"{v:.3f}", va="center", fontsize=8)
axs[1].set(title="Minimum resilience index (higher is better)", xlim=(0, 1.05)); axs[1].grid(axis="y", alpha=0)
save(fig, "scenario_summary.png")

# ---- 6. dual shock -------------------------------------------------------
s7 = runs["7. Dual shock"]
fig, axs = plt.subplots(1, 3, figsize=(13, 3.9))
for ax, col, t, yl in [(axs[0], DEM, "Vaccine demand", "Doses/month"), (axs[1], SL, "Service level", ""), (axs[2], RES, "Strategic reserve", "Doses")]:
    shade(ax); ax.plot(base.index, base[col], color="#222", label="Baseline"); ax.plot(s7.index, s7[col], color="#8c564b", label="Dual shock")
    ax.set(title=t, xlabel="Month", ylabel=yl)
axs[1].legend(fontsize=8, loc="lower right")
fig.suptitle("Scenario 7: supply disruption plus a demand surge", weight="bold", y=.99)
save(fig, "dual_shock.png")
print("Figures written to", OUT)
