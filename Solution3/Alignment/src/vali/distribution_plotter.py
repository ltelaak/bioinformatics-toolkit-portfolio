import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

bins     = ['0-10%','10-20%','20-30%','30-40%','40-50%',
            '50-60%','60-70%','70-80%','80-90%','90-100%']
pairs    = [63, 500, 500, 500, 500, 472, 358, 217, 197, 29]
families = [25, 220, 242, 236, 247, 226, 188, 136, 127, 20]
cap      = 500
total    = sum(pairs)

colors = ['#DD8452' if p < cap else '#4C72B0' for p in pairs]

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(bins))

bars = ax.bar(x, pairs, width=0.55, color=colors, edgecolor='white', linewidth=0.8, zorder=3)

ax.axhline(cap, color='gray', linestyle='--', linewidth=1.3, zorder=2)
ax.text(len(bins) - 0.5, cap + 8, f'Cap = {cap}', color='gray', fontsize=9, ha='right')

for bar, p, f in zip(bars, pairs, families):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10,
            str(p), ha='center', va='bottom', fontsize=10, fontweight='bold')
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() / 2,
            f'{f} fam.', ha='center', va='center', fontsize=8.5,
            color='white', fontweight='bold')

ax.set_xticks(x)
ax.set_xticklabels(bins, rotation=30, ha='right', fontsize=10)
ax.set_xlabel('Sequence Identity Bin', fontsize=11, labelpad=8)
ax.set_ylabel('Number of Pairs', fontsize=11)
ax.set_title(f'Testset Class Distribution  (n = {total:,} pairs total)\n'
             f'Cap = {cap}/bin · max 3 pairs/family · Zahlen in Balken = unique Familien',
             fontsize=11)
ax.set_ylim(0, 590)
ax.yaxis.grid(True, linestyle=':', alpha=0.5, zorder=0)
ax.set_axisbelow(True)

green_patch = mpatches.Patch(color='#DD8452', label='Cap reached')
red_patch   = mpatches.Patch(color='#4C72B0', label='Below cap (natural scarcity)')
ax.legend(handles=[green_patch, red_patch], loc='upper right', fontsize=9)

plt.tight_layout()
plt.savefig('Solution3/Alignment/src/vali/results/plots/500_cap/dataset_distribution_500.png', dpi=150)
plt.show()
