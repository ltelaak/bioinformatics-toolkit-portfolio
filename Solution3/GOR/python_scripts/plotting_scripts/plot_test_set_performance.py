#!/usr/bin/python3

from argparse import ArgumentParser
import matplotlib.pyplot as plt
import numpy as np
import os

parser = ArgumentParser()

parser.add_argument('--base-dir', dest='base_dir', required=True)
parser.add_argument('--out-path-q', dest='out_path_q', required=True)
parser.add_argument('--out-path-sov', dest='out_path_sov', required=True)

args = parser.parse_args()

base_dir = args.base_dir
out_path_q = args.out_path_q
out_path_sov = args.out_path_sov

# 1. Define your methods and Test Set data
methods = ['GOR I', 'GOR III', 'GOR IV']

mean_q3 = list()
std_q3  = list()

mean_qh = list()
std_qh  = list()

mean_qe = list()
std_qe  = list()

mean_qc = list()
std_qc  = list()

mean_sov = list()
std_sov  = list()

mean_sovh = list()
std_sovh  = list()

mean_sove = list()
std_sove  = list()

mean_sovc = list()
std_sovc  = list()

for method in ['gor1', 'gor3', 'gor4']:
    with open(os.path.join(base_dir, f'{method}.sum'), 'r') as sum_file:
        line_list = sum_file.readlines()
        mean_q3.append(float(line_list[1].split()[1]))
        mean_qh.append(float(line_list[2].split()[1]))
        mean_qe.append(float(line_list[3].split()[1]))
        mean_qc.append(float(line_list[4].split()[1]))
        mean_sov.append(float(line_list[5].split()[1]))
        mean_sovh.append(float(line_list[6].split()[1]))
        mean_sove.append(float(line_list[7].split()[1]))
        mean_sovc.append(float(line_list[8].split()[1]))

        std_q3.append(float(line_list[1].split()[2]))
        std_qh.append(float(line_list[2].split()[2]))
        std_qe.append(float(line_list[3].split()[2]))
        std_qc.append(float(line_list[4].split()[2]))
        std_sov.append(float(line_list[5].split()[2]))
        std_sovh.append(float(line_list[6].split()[2]))
        std_sove.append(float(line_list[7].split()[2]))
        std_sovc.append(float(line_list[8].split()[2]))


# 2. Reusable plotting function mimicking your original style
def create_performance_plot(title, filename, means, stds, labels):
    x = np.arange(len(methods))
    
    # --- VISUAL HIERARCHY ---
    # Make the main score wider, and the sub-scores narrower
    w_main = 0.26  
    w_sub = 0.16   
    
    # Calculate offsets to create a small gap between the main score and the sub-scores
    off_main = -0.27
    off_h = 0.00
    off_e = 0.16
    off_c = 0.32

    fig, ax = plt.subplots(figsize=(12, 6))

    # Plot Main Score (Wider, separated)
    rects1 = ax.bar(x + off_main, means[0], w_main, label=labels[0], 
                    yerr=stds[0], capsize=5, color='#4C72B0', edgecolor='black')
    
    # Plot Additional Scores (Narrower, grouped together)
    rects2 = ax.bar(x + off_h, means[1], w_sub, label=labels[1], 
                    yerr=stds[1], capsize=5, color='#DD8452', edgecolor='black')
    
    rects3 = ax.bar(x + off_e, means[2], w_sub, label=labels[2], 
                    yerr=stds[2], capsize=5, color='#55A868', edgecolor='black')
    
    rects4 = ax.bar(x + off_c, means[3], w_sub, label=labels[3], 
                    yerr=stds[3], capsize=5, color='#C44E52', edgecolor='black')

    # Customize axes and labels
    ax.set_ylabel('Performance (%)', fontsize=12)
    ax.set_xlabel('GOR Methods', fontsize=12)
    ax.set_title(title, fontsize=14, pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=11)
    
    # Y-limit set to 110 because error bars exceed 100%
    ax.set_ylim(0, 100) 
    
    # Legend placed strictly outside
    ax.legend(loc='upper left', bbox_to_anchor=(1.02, 1), fontsize=11)
    
    ax.yaxis.grid(True, linestyle='--', alpha=0.7)
    ax.set_axisbelow(True)

    # Attach text labels dynamically at the BOTTOM of the bars
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.1f}',
                        xy=(rect.get_x() + rect.get_width() / 2, 0), # Anchored at y=0 (bottom)
                        xytext=(0, 5),  # 5 points vertical offset 
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=10, 
                        color='white', fontweight='bold')

    autolabel(rects1)
    autolabel(rects2)
    autolabel(rects3)
    autolabel(rects4)

    fig.tight_layout()
    # bbox_inches='tight' forces Matplotlib to expand the saved image to fit the outside legend
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.show()

# ==========================================
# 3. Generate the Plots
# ==========================================

# Plot 1: Q-Scores
create_performance_plot(
    title='Q-Score Performance of GOR Methods on Test Set (Trained on CB513)',
    filename=out_path_q,
    means=[mean_q3, mean_qh, mean_qe, mean_qc],
    stds=[std_q3, std_qh, std_qe, std_qc],
    labels=['Mean Q3', 'Mean QH', 'Mean QE', 'Mean QC']
)

# Plot 2: SOV-Scores
create_performance_plot(
    title='SOV Performance of GOR Methods on Test Set (Trained on CB513)',
    filename=out_path_sov,
    means=[mean_sov, mean_sovh, mean_sove, mean_sovc],
    stds=[std_sov, std_sovh, std_sove, std_sovc],
    labels=['Mean SOV', 'Mean SOV_H', 'Mean SOV_E', 'Mean SOV_C']
)