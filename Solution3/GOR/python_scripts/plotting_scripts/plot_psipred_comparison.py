import matplotlib.pyplot as plt
import numpy as np
import os

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


def read_cv_values():
    gor_dict = ['gor1', 'gor3', 'gor4', 'gor5gor1', 'gor5gor3', 'gor5gor4']
    q3_data = [[] for _ in range(6)]
    sov_data = [[] for _ in range(6)]
    q3_std_extracted = [[] for _ in range(6)]
    sov_std_extracted = [[] for _ in range(6)]
    
    base_dir = f'{PROJECT_ROOT}/Solution3/GOR/datasets/hobohm97/validation/'
    
    for n_split in range(1, 6):
        for method in ['gor1', 'gor3', 'gor4']:
            curr_gor = os.path.join(base_dir, f'hobohm97_cb513_{method}.sum')
            curr_gor_5 = os.path.join(base_dir, f'hobohm97_cb513_gor5{method}.sum')

            try:
                with open(curr_gor, 'r') as in_file:
                    all_lines = in_file.readlines()
                    idx = gor_dict.index(method)
                    q3_data[idx].append(float(all_lines[1].split()[1]))
                    q3_std_extracted[idx].append(float(all_lines[1].split()[2]))
                    sov_data[idx].append(float(all_lines[5].split()[1]))
                    sov_std_extracted[idx].append(float(all_lines[5].split()[2]))

                with open(curr_gor_5, 'r') as in_file:
                    all_lines = in_file.readlines()
                    idx_5 = gor_dict.index('gor5' + method)
                    q3_data[idx_5].append(float(all_lines[1].split()[1]))
                    q3_std_extracted[idx_5].append(float(all_lines[1].split()[2]))
                    sov_data[idx_5].append(float(all_lines[5].split()[1]))
                    sov_std_extracted[idx_5].append(float(all_lines[5].split()[2]))
            except (FileNotFoundError, IndexError):
                pass 
                
    return (np.array(q3_data), np.array(q3_std_extracted), 
            np.array(sov_data), np.array(sov_std_extracted))

raw_q3, raw_q3_std, raw_sov, raw_sov_std = read_cv_values()

mean_q3 = np.mean(raw_q3, axis=1) if raw_q3.size > 0 else np.zeros(6)
mean_sov = np.mean(raw_sov, axis=1) if raw_sov.size > 0 else np.zeros(6)
final_std_q3 = np.mean(raw_q3_std, axis=1) if raw_q3_std.size > 0 else np.zeros(6)
final_std_sov = np.mean(raw_sov_std, axis=1) if raw_sov_std.size > 0 else np.zeros(6)

# PSIPRED Baselines + NEU: StdDevs
psipred_q3 = 79.9
psipred_q3_std = 9.3 
psipred_sov = 77.1 
psipred_sov_std = 14.1

# ==========================================
# 2. Plotting (Zwei Cluster, Rote Ziellinien & PSIPRED Shaded Error)
# ==========================================
model_names = ['GOR I', 'GOR III', 'GOR IV', 'GOR V | I', 'GOR V | III', 'GOR V | IV']
metrics = ['Mean Q3 Score', 'Mean SOV Score']
colors = ['#4C72B0', '#DD8452', '#55A868', '#C44E52', '#8172B3', '#8C564B']

x = np.arange(len(metrics))
width = 0.12  
offsets = np.linspace(-2.5 * width, 2.5 * width, 6)

fig, ax = plt.subplots(figsize=(14, 7))

# 1. GOR Balken mit Error Bars
for i in range(6):
    model_means = [mean_q3[i], mean_sov[i]]
    model_stds = [final_std_q3[i], final_std_sov[i]]
    
    rects = ax.bar(x + offsets[i], model_means, width, label=model_names[i],
                   yerr=model_stds, capsize=5, error_kw={'linewidth': 1.5, 'ecolor': 'black'}, 
                   color=colors[i], edgecolor='black', zorder=3)
                   
    for rect in rects:
        height = rect.get_height()
        if height > 0:
            ax.annotate(f'{height:.1f}',
                        xy=(rect.get_x() + rect.get_width() / 2, 0), 
                        xytext=(0, 6), textcoords="offset points",
                        ha='center', va='bottom', fontsize=12, 
                        color='white', fontweight='bold')

# 2. PSIPRED-Bereiche (Mittelwert + NEU: Shaded Area für StdDev)
line_width = 3.2 * width 

for i, (p_mean, p_std) in enumerate(zip([psipred_q3, psipred_sov], [psipred_q3_std, psipred_sov_std])):
    x_pos = x[i]
    # Rote gestrichelte Mittellinie
    ax.hlines(y=p_mean, xmin=x_pos - line_width, xmax=x_pos + line_width, 
              color='#E63946', linestyle='--', linewidth=2.5, zorder=4, 
              label='PSIPRED ± STD' if i == 0 else "")
    
    # NEU: Fehlerbereich (Shaded Area) für PSIPRED
    ax.fill_between([x_pos - line_width, x_pos + line_width], 
                    p_mean - p_std, p_mean + p_std, 
                    color='#E63946', alpha=0.15, zorder=2)
    
    # Text-Label
    ax.annotate(f'{p_mean:.1f}%', xy=(x_pos + line_width, p_mean), xytext=(6, 0), 
                textcoords="offset points", ha='left', va='center', 
                fontsize=11, fontweight='bold', color='#E63946')

# 3. Styling
ax.set_ylabel('Performance (%)', fontsize=13, fontweight='bold')
ax.set_title('Performance Comparison on CB513: GOR (Trained on hobohm97) vs. PSIPRED', fontsize=16, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(metrics, fontsize=14, fontweight='bold')

ax.set_ylim(0, 100) 
ax.axhline(y=100, color='black', linestyle='-', linewidth=1.5, alpha=0.8, zorder=5)

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.yaxis.grid(True, linestyle='-', alpha=0.3, zorder=0)
ax.set_axisbelow(True)

ax.legend(title='Prediction Methods', loc='upper left', bbox_to_anchor=(1.02, 1), fontsize=11, title_fontsize=12)

fig.tight_layout()
plt.savefig(f'{PROJECT_ROOT}/Solution3/GOR/plots/psipred_comparison_new.png', dpi=300)
plt.show()