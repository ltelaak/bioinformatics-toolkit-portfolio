import matplotlib.pyplot as plt
import numpy as np
import os
from argparse import ArgumentParser

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


parser = ArgumentParser()

parser.add_argument('--out-path', dest='out_path', required=True)

args = parser.parse_args()

out_path = args.out_path

def read_cv_values(window_size):
    gor_dict = ['gor1', 'gor3', 'gor4', 'gor5gor1', 'gor5gor3', 'gor5gor4']
    sov_data = [[], [], [], [], [], []]
    base_dir = f'{PROJECT_ROOT}/Solution3/GOR/cv_files/w_{window_size}/cv_val_summary'
    for n_split in range(1, 6):
        for method in ['gor1', 'gor3', 'gor4']:
            curr_gor_dir = os.path.join(base_dir, method, f'split_{n_split}_{method}.sum')
            curr_gor5_dir = os.path.join(base_dir, 'gor5', method, f'fold_{n_split}_gor5{method}.sum')
            
            with open(curr_gor_dir, 'r') as in_file:
                all_lines = in_file.readlines()
                mean_sov = float(all_lines[5].split()[1])
                sov_data[gor_dict.index(method)].append(mean_sov)

            with open(curr_gor5_dir, 'r') as in_file:
                all_lines = in_file.readlines()
                mean_sov = float(all_lines[5].split()[1])
                sov_data[gor_dict.index('gor5' + method)].append(mean_sov)
    return np.array(sov_data)

methods = ['GOR I', 'GOR III', 'GOR IV', 'GOR V | I', 'GOR V | III', 'GOR V | IV']
window_sizes = [9, 13, 17, 21, 25] 

sov_list = list()
for window_size in window_sizes:
    sov_list.append(read_cv_values(window_size=window_size))

mean_sov = np.column_stack([np.mean(data, axis=1) for data in sov_list])
std_sov = np.column_stack([np.std(data, axis=1) for data in sov_list])

fig, axes = plt.subplots(nrows=2, ncols=3, figsize=(16, 10))
axes = axes.flatten()

single_color = '#4C72B0' 

for i, ax in enumerate(axes):
    x_vals = window_sizes
    y_means = mean_sov[i, :]
    y_stds = std_sov[i, :]
    
    ax.plot(x_vals, y_means, marker='o', markersize=6, linewidth=2.5, 
            color=single_color, label='Mean SOV')
    
    ax.fill_between(x_vals, y_means - y_stds, y_means + y_stds, 
                    color=single_color, alpha=0.2, label='± 1 STD')
    
    ax.set_title(methods[i], fontsize=14, fontweight='bold', pad=10)
    ax.set_xticks(window_sizes)
    ax.set_xticklabels([f"w={ws}" for ws in window_sizes], fontsize=11)
    
    ax.set_ylim(0, 100)
    ax.set_ylabel('Mean SOV (%)', fontsize=11)
    
    ax.grid(True, linestyle='--', alpha=0.6)
    
    for x, y in zip(x_vals, y_means):
        ax.annotate(f'{y:.1f}', xy=(x, y), xytext=(0, 10), textcoords='offset points', 
                    ha='center', va='bottom', fontsize=12)

fig.supxlabel('Window Size', fontsize=15, fontweight='bold', y=0.02)
fig.suptitle('Trend of SOV Performance by Window Size across GOR Methods (5-Fold CV on CB513)', fontsize=18, y=0.98)

handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0.93), ncol=2, fontsize=12)

fig.tight_layout(rect=[0.01, 0.03, 1, 0.88]) 
plt.subplots_adjust(wspace=0.25)

if out_path:
    plt.savefig(out_path, dpi=300)
else:
    plt.show()

