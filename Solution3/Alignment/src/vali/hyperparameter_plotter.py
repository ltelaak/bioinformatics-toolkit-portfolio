#!usr/bin/python3
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


INPUT  = f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/results/plots/hyperparameter_test_max_3_family/results_bonus_gap_params.tsv"
OUTPUT_DIR = f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/results/plots/hyperparameter_test_max_3_family"
os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT, sep='\t')
df['gap_open']   = pd.to_numeric(df['gap_open'],   errors='coerce')
df['gap_extend'] = pd.to_numeric(df['gap_extend'],  errors='coerce')

BINS = ['0-10%','10-20%','20-30%','30-40%','40-50%',
        '50-60%','60-70%','70-80%','80-90%','90-100%']
x = np.arange(len(BINS))

plt.rcParams.update({'font.size': 10, 'figure.dpi': 150})

NW_COLORS   = ['#1f77b4','#ff7f0e','#2ca02c','#d62728','#9467bd','#8c564b','#e377c2']
OPEN_COLORS = ['#1f77b4','#ff7f0e','#2ca02c','#d62728','#9467bd','#8c564b']   
EXT_COLORS  = ['#1f77b4','#ff7f0e','#2ca02c','#d62728','#8c564b']

def get_mean_f1_per_bin(sub):
    return [sub[sub['bin'] == b]['f1'].mean() for b in BINS]

nw = df[df['algorithm'] == 'NW']
#nw_gaps = sorted(nw['gap_open'].dropna().unique())
nw_gaps = [-1, -4, -6, -10]


fig, ax = plt.subplots(figsize=(11, 5))
for i, g in enumerate(nw_gaps):
    sub = nw[nw['gap_open'] == g]
    ax.plot(x, get_mean_f1_per_bin(sub),
            color=NW_COLORS[i], lw=2, marker='o', ms=4,
            label=f'gap = {int(g)}')

ax.set_xticks(x)
ax.set_xticklabels(BINS, rotation=30, ha='right')
ax.set_xlabel('Sequence Identity Bin')
ax.set_ylabel('Mean F1 Score')
ax.set_title('NW (Dayhoff) – Linear Gap Penalty Impact on F1')
ax.legend(ncol=2, fontsize=8)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'plot_bonus_nw_gap.png'))
plt.close()
print("✓ Plot 1 gespeichert")


gotoh = df[df['algorithm'] == 'Gotoh']
FIX_OPEN = -12
sub_open = gotoh[gotoh['gap_open'] == FIX_OPEN]
#ext_vals = sorted(sub_open['gap_extend'].dropna().unique())
ext_vals = [-1, -2, -4, -8]

fig, ax = plt.subplots(figsize=(11, 5))
for i, ge in enumerate(ext_vals):
    sub = sub_open[sub_open['gap_extend'] == ge]
    ax.plot(x, get_mean_f1_per_bin(sub),
            color=EXT_COLORS[i], lw=2, marker='s', ms=4,
            label=f'gap_extend = {int(ge)}')

ax.set_xticks(x)
ax.set_xticklabels(BINS, rotation=30, ha='right')
ax.set_xlabel('Sequence Identity Bin')
ax.set_ylabel('Mean F1 Score')
ax.set_title(f'Gotoh (Dayhoff) – gap_extend Impact (gap_open fixed = {FIX_OPEN})')
ax.legend(ncol=2, fontsize=8)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'plot_bonus_gotoh_extend.png'))
plt.close()
print("✓ Plot 2 gespeichert")

FIX_EXT = -1
sub_ext = gotoh[gotoh['gap_extend'] == FIX_EXT]
#open_vals = sorted(sub_ext['gap_open'].dropna().unique())
open_vals = [-2, -6, -10, -12]

fig, ax = plt.subplots(figsize=(11, 5))
for i, go in enumerate(open_vals):
    sub = sub_ext[sub_ext['gap_open'] == go]
    ax.plot(x, get_mean_f1_per_bin(sub),
            color=OPEN_COLORS[i], lw=2, marker='^', ms=4,
            label=f'gap_open = {int(go)}')

ax.set_xticks(x)
ax.set_xticklabels(BINS, rotation=30, ha='right')
ax.set_xlabel('Sequence Identity Bin')
ax.set_ylabel('Mean F1 Score')
ax.set_title(f'Gotoh (Dayhoff) – gap_open Impact (gap_extend fixed = {FIX_EXT})')
ax.legend(ncol=2, fontsize=8)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'plot_bonus_gotoh_open.png'))
plt.close()
print("✓ Plot 3 gespeichert")
