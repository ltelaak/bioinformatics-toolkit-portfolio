#!/usr/bin/env python3

import matplotlib.pyplot as plt
import numpy as np
import os
from argparse import ArgumentParser

def read_cv_values(sum_dir):
    gor_dict = ['gor1', 'gor3', 'gor4', 'gor5gor1', 'gor5gor3', 'gor5gor4']
    
    data = {
        'Q3': [[] for _ in range(6)], 'QH': [[] for _ in range(6)], 
        'QE': [[] for _ in range(6)], 'QC': [[] for _ in range(6)],
        'SOV': [[] for _ in range(6)], 'SOVH': [[] for _ in range(6)], 
        'SOVE': [[] for _ in range(6)], 'SOVC': [[] for _ in range(6)]
    }

    for n_split in range(1, 6):
        for method in ['gor1', 'gor3', 'gor4']:
            curr_gor_dir = os.path.join(sum_dir, method, f'split_{n_split}_{method}.sum')
            if os.path.exists(curr_gor_dir):
                with open(curr_gor_dir, 'r') as in_file:
                    all_lines = in_file.readlines()
                    idx = gor_dict.index(method)
                    
                    data['Q3'][idx].append(float(all_lines[1].split()[1]))
                    data['QH'][idx].append(float(all_lines[2].split()[1]))
                    data['QE'][idx].append(float(all_lines[3].split()[1]))
                    data['QC'][idx].append(float(all_lines[4].split()[1]))
                    
                    data['SOV'][idx].append(float(all_lines[5].split()[1]))
                    data['SOVH'][idx].append(float(all_lines[6].split()[1]))
                    data['SOVE'][idx].append(float(all_lines[7].split()[1]))
                    data['SOVC'][idx].append(float(all_lines[8].split()[1]))

            curr_gor5_dir = os.path.join(sum_dir, 'gor5', method, f'fold_{n_split}_gor5{method}.sum')
            if os.path.exists(curr_gor5_dir):
                with open(curr_gor5_dir, 'r') as in_file:
                    all_lines = in_file.readlines()
                    idx = gor_dict.index('gor5' + method)
                    
                    data['Q3'][idx].append(float(all_lines[1].split()[1]))
                    data['QH'][idx].append(float(all_lines[2].split()[1]))
                    data['QE'][idx].append(float(all_lines[3].split()[1]))
                    data['QC'][idx].append(float(all_lines[4].split()[1]))
                    
                    data['SOV'][idx].append(float(all_lines[5].split()[1]))
                    data['SOVH'][idx].append(float(all_lines[6].split()[1]))
                    data['SOVE'][idx].append(float(all_lines[7].split()[1]))
                    data['SOVC'][idx].append(float(all_lines[8].split()[1]))

    for key in data:
        data[key] = np.array(data[key])
        
    return data

def create_bar_plot(metric_names, datasets, title, out_path):
    means = {name: np.mean(data, axis=1) for name, data in zip(metric_names, datasets)}
    stds = {name: np.std(data, axis=1) for name, data in zip(metric_names, datasets)}

    labels = ['GOR I', 'GOR III', 'GOR IV', 'GOR V (I)', 'GOR V (III)', 'GOR V (IV)']
    x = np.arange(len(labels))
    
    colors = ['#4C72B0', '#DD8452', '#55A868', '#C44E52']
    
    # Hauptscore ist 0.22 breit, die anderen 0.16. Das gibt den Zahlen in den dünnen Balken mehr Platz.
    widths = [0.22, 0.16, 0.16, 0.16]
    
    # Offsets neu berechnet für lückenloses Aneinanderliegen
    offsets = [-0.21, -0.02, 0.14, 0.30]
    
    # Figur deutlich breiter gemacht (20 statt 16), um die Balken horizontal zu strecken
    fig, ax = plt.subplots(figsize=(20, 6), dpi=150)

    for i, (key, color) in enumerate(zip(means.keys(), colors)):
        bars = ax.bar(x + offsets[i], means[key], widths[i], 
                      yerr=stds[key], label=key, 
                      color=color, edgecolor='black', capsize=5)
        
        for bar, val, std_val in zip(bars, means[key], stds[key]):
            if not np.isnan(val):
                # Schriftgröße auf 10 erhöht
                ax.text(bar.get_x() + bar.get_width() / 2, 1.5,
                        f'{val:.1f}', 
                        ha='center', va='bottom', 
                        color='white', fontweight='bold', fontsize=10)
                
                # Standardabweichung über den Errorbars: Schriftgröße auf 10 erhöht und y-Offset leicht vergrößert
                if not np.isnan(std_val):
                    ax.text(bar.get_x() + bar.get_width() / 2, val + std_val + 2.0,
                            f'±{std_val:.1f}', 
                            ha='center', va='bottom', 
                            color='black', fontsize=10)

    ax.set_ylim(0, 100)
    ax.set_ylabel('Performance (%)', fontsize=14)
    ax.set_xlabel('GOR Methods', fontsize=14)
    ax.set_title(title, fontsize=16, pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=12)
    
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), 
              fontsize=12, edgecolor='black', ncol=4)
    
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(out_path, bbox_inches='tight')
    print(f"Plot erfolgreich gespeichert unter: {out_path}")

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--cv-sum-dir', dest='sum_dir', required=True, type=str)
    parser.add_argument('--out-path', dest='out_path', required=True, type=str)
    args = parser.parse_args()

    parsed_data = read_cv_values(args.sum_dir)
    
    base_path, ext = os.path.splitext(args.out_path)
    if ext == '':
        ext = '.png'
        
    out_q = f"{base_path}_Q_Scores{ext}"
    out_sov = f"{base_path}_SOV_Scores{ext}"

    create_bar_plot(
        metric_names=['Mean Q3', 'Mean QH', 'Mean QE', 'Mean QC'],
        datasets=[parsed_data['Q3'], parsed_data['QH'], parsed_data['QE'], parsed_data['QC']],
        title='Q-Score Performance of GOR Methods on Test Set (Trained on CB513)',
        out_path=out_q
    )

    create_bar_plot(
        metric_names=['Mean SOV', 'Mean SOV_H', 'Mean SOV_E', 'Mean SOV_C'],
        datasets=[parsed_data['SOV'], parsed_data['SOVH'], parsed_data['SOVE'], parsed_data['SOVC']],
        title='SOV Performance of GOR Methods on Test Set (Trained on CB513)',
        out_path=out_sov
    )