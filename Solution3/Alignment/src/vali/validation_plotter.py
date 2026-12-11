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



OUTPUT_DIR = f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/results/plots/max_3_per_family"
os.makedirs(OUTPUT_DIR, exist_ok=True)


df = pd.read_csv(f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/results/cap_per_family_3/results_cap_family_3.tsv", sep='\t')

BINS = ['0-10%','10-20%','20-30%','30-40%','40-50%',
        '50-60%','60-70%','70-80%','80-90%','90-100%']
MATRICES   = ['dayhoff', 'blosum62', 'pam250', 'BlakeCohenMatrix']
MAT_LABELS = ['Dayhoff', 'BLOSUM62', 'PAM250', 'BlakeCohen']
SCORES     = ['mean_sensitivity','mean_specificity','mean_coverage','mean_mse','mean_inverse_mse']
SCORE_LABELS = ['Sensitivity','Specificity','Coverage','MSE','Inv. MSE']

COLORS = ['#4C72B0','#E53935','#43A047','#DD8452']

plt.rcParams.update({'font.size': 10, 'figure.dpi': 150})

def get(mat, algo, col):
    sub = df[(df['matrix']==mat) & (df['algorithm']==algo)]
    sub = sub.set_index('bin').reindex(BINS)
    return sub[col].values

x = np.arange(len(BINS))

for score_col, score_label in zip(SCORES, SCORE_LABELS):
    fig, ax = plt.subplots(figsize=(11, 5))
    for i, (mat, label) in enumerate(zip(MATRICES, MAT_LABELS)):
        ax.plot(x, get(mat, 'NW',    score_col), color=COLORS[i], ls='--',
                lw=1.5, marker='o', ms=4, label=f'NW – {label}')
        ax.plot(x, get(mat, 'Gotoh', score_col), color=COLORS[i], ls='-',
                lw=2,   marker='s', ms=4, label=f'Gotoh – {label}')
    ax.set_xticks(x)
    ax.set_xticklabels(BINS, rotation=30, ha='right')
    ax.set_xlabel('Sequence Identity Bin')
    ax.set_ylabel(f'Mean {score_label}')
    ax.set_title(f'{score_label} vs. Sequence Identity  –  NW (dashed) vs. Gotoh (solid)')
    ax.legend(ncol=2, fontsize=8, loc='upper left' if score_col != 'mean_mse' and score_col != 'mean_inverse_mse' else 'upper right')
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    fname = f'plot_line_{score_label.lower().replace(". ","_").replace(" ","_")}.png'
    plt.savefig(os.path.join(OUTPUT_DIR,fname))
    plt.close()
    print(f"Saved {fname}")