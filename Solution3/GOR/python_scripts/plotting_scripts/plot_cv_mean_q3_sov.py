#!/usr/bin/python3

import matplotlib.pyplot as plt
import numpy as np
import os
from argparse import ArgumentParser

parser = ArgumentParser()
parser.add_argument('--cv-sum-dir', dest='sum_dir', required=True, type=str)
parser.add_argument('--out-path', dest='out_path', required=True, type=str)
args = parser.parse_args()

sum_dir = args.sum_dir
out_path = args.out_path

def read_cv_values(sum_dir):
    gor_dict = ['gor1', 'gor3', 'gor4', 'gor5gor1', 'gor5gor3', 'gor5gor4']
    q3_data = [[], [], [], [], [], []]
    sov_data = [[], [], [], [], [], []]
    
    for n_split in range(1, 6):
        for method in ['gor1', 'gor3', 'gor4']:
            curr_gor_dir = os.path.join(sum_dir, method, f'split_{n_split}_{method}.sum')
            curr_gor5_dir = os.path.join(sum_dir, 'gor5', method, f'fold_{n_split}_gor5{method}.sum')
            
            with open(curr_gor_dir, 'r') as in_file:
                all_lines = in_file.readlines()
                mean_q3 = float(all_lines[1].split()[1])
                mean_sov = float(all_lines[5].split()[1])
                q3_data[gor_dict.index(method)].append(mean_q3)
                sov_data[gor_dict.index(method)].append(mean_sov)

            with open(curr_gor5_dir, 'r') as in_file:
                all_lines = in_file.readlines()
                mean_q3 = float(all_lines[1].split()[1])
                mean_sov = float(all_lines[5].split()[1])
                q3_data[gor_dict.index('gor5' + method)].append(mean_q3)
                sov_data[gor_dict.index('gor5' + method)].append(mean_sov)
    return np.array(q3_data), np.array(sov_data)

def plot_cv(sum_dir, out_path):
    methods = ['GOR I', 'GOR III', 'GOR IV', 'GOR V | I', 'GOR V | III', 'GOR V | IV']

    q3_data, sov_data = read_cv_values(sum_dir)

    mean_q3 = np.mean(q3_data, axis=1)
    std_q3 = np.std(q3_data, axis=1)

    mean_sov = np.mean(sov_data, axis=1)
    std_sov = np.std(sov_data, axis=1)

    x = np.arange(len(methods))
    width = 0.35

    fig, ax = plt.subplots(figsize=(12, 6))

    rects1 = ax.bar(x - width/2, mean_q3, width, label='Mean Q3', 
                    yerr=std_q3, capsize=5,
                    color='#4C72B0', edgecolor='black')

    rects2 = ax.bar(x + width/2, mean_sov, width, label='Mean SOV', 
                    yerr=std_sov, capsize=5, 
                    color='#DD8452', edgecolor='black')

    ax.set_ylabel('Performance (%)', fontsize=12)
    ax.set_xlabel('GOR Methods', fontsize=12)
    ax.set_title('Mean Q3 and SOV Performance of GOR Methods (5-Fold CV on CB513) with Window Size 17', fontsize=14, pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=11)
    ax.set_ylim(0, 100) 
    ax.legend(loc='upper left', fontsize=11)
    ax.yaxis.grid(True, linestyle='--', alpha=0.7)
    ax.set_axisbelow(True)

    # Function to add both mean at the bottom and std over the error bars
    def autolabel(rects, stds):
        for rect, std in zip(rects, stds):
            height = rect.get_height()
            
            # Label for the mean at the bottom of the bar
            ax.annotate(f'{height:.1f}',
                        xy=(rect.get_x() + rect.get_width() / 2, 0),
                        xytext=(0, 5),  
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=10, 
                        color='white', weight='bold')

            # Label for the std above the error bar cap
            ax.annotate(f'±{std:.1f}',
                        xy=(rect.get_x() + rect.get_width() / 2, height + std),
                        xytext=(0, 3),  # 3 points offset above the error bar
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=9, 
                        color='black')

    # Pass the standard deviations into the function
    autolabel(rects1, std_q3)
    autolabel(rects2, std_sov)

    fig.tight_layout()
    if out_path:
        plt.savefig(out_path, dpi=300)
    else:
        plt.show()

plot_cv(sum_dir=sum_dir, out_path=out_path)