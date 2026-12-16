#!/usr/bin/python3

from argparse import ArgumentParser
import os
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

# Globale Schriftgrößen
plt.rcParams.update({
    'font.size': 16,         
    'xtick.labelsize': 18,    
    'ytick.labelsize': 16,    
})

parser = ArgumentParser()
parser.add_argument('--sum', dest='sum_path', required=True, type=str)
parser.add_argument('--out-plot', dest='out_path')
args = parser.parse_args()

sum_path = args.sum_path
out_path = args.out_path

def as_number(text):
    """Parse a score, accepting a comma as the decimal separator.

    The Java validator formats numbers with the JVM's locale, so on a German
    system a summary reads "53,3" rather than "53.3".
    """
    return float(text.replace(',', '.'))


def read_sum(sum_path):
    data = {'score': ['Q3', 'QH', 'QE', 'QC', 'SOV', 'SOV_H', 'SOV_E', 'SOV_C'],
            'mean': [], 'std': [], 'min': [], 'max': [], 'median': [], 'q5': [], 'q95': []}
    with open(sum_path, 'r') as in_data:
        for line in in_data:
            if line.startswith('Score') or not line.strip():
                continue
            entry_list = line.split()
            data['mean'].append(as_number(entry_list[1]))
            data['std'].append(as_number(entry_list[2]))
            data['min'].append(as_number(entry_list[3]))
            data['max'].append(as_number(entry_list[4]))
            data['median'].append(as_number(entry_list[5]))
            data['q5'].append(as_number(entry_list[6]))
            data['q95'].append(as_number(entry_list[7]))
    return data

def plot_sum(sum_path, out_path):
    data = read_sum(sum_path)
    scores, means, stds, medians = data['score'], data['mean'], data['std'], data['median']
    
    widths = [0.8 if s in ['Q3', 'SOV'] else 0.5 for s in scores]
    x_pos = []
    current_x = 0
    for i, w in enumerate(widths):
        if i == 0:
            x_pos.append(current_x)
        elif scores[i] == 'SOV':
            current_x += (widths[i-1]/2 + w/2 + 1.0) 
            x_pos.append(current_x)
        else:
            current_x += (widths[i-1]/2 + w/2 + 0.1) 
            x_pos.append(current_x)
            
    bar_colors = []
    for s in scores:
        if s == 'Q3': bar_colors.append('#4C72B0')
        elif s.startswith('Q'): bar_colors.append('#93AED4')
        elif s == 'SOV': bar_colors.append('#DD8452')
        else: bar_colors.append('#EBB393')
    
    fig, ax = plt.subplots(figsize=(18, 10)) 
    
    bars = ax.bar(x_pos, means, width=widths, yerr=stds, capsize=7, 
                  color=bar_colors, edgecolor='black', alpha=1.0, 
                  error_kw={'elinewidth':2}, zorder=3)
    
    ax.scatter(x_pos, medians, color='black', edgecolor='white', marker='D', zorder=5, s=100)
    
    for i, bar in enumerate(bars):
        mean_val = means[i]
        median_val = medians[i]
        x_center = bar.get_x() + bar.get_width() / 2
        
        ax.text(x_center, 5, f'{mean_val:.2f}', ha='center', va='bottom', 
                color='white', fontweight='black', fontsize=20, zorder=6) 
        
        ax.text(x_center, median_val + 2, f'{median_val:.2f}', ha='center', va='bottom', 
                fontsize=16, fontweight='bold',
                bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', pad=0.5), zorder=6)

    ax.set_ylim(0, 100) 
    ax.set_ylabel('Performance (%)', labelpad=15, fontsize=20) 
    ax.set_title('Summary of GOR Prediction Scores for given Dataset', pad=20, fontsize=26) 
    
    ax.set_xticks(x_pos)
    xticklabels = ax.set_xticklabels(scores)
    
    for tick in xticklabels:
        if tick.get_text() in ['Q3', 'SOV']:
            tick.set_fontweight('black')
            tick.set_fontsize(20) 
        else:
            tick.set_fontsize(18) 
            
    ax.set_xlim(x_pos[0] - 1.0, x_pos[-1] + 1.0)
            
    custom_legend = [
        Patch(facecolor='#4C72B0', edgecolor='black', label='Mean (Q-Scores)'),
        Patch(facecolor='#DD8452', edgecolor='black', label='Mean (SOV-Scores)'),
        # Markergröße wieder auf 10 erhöht für eine größere Legende
        Line2D([0], [0], marker='D', color='w', label='Median',
               markerfacecolor='black', markeredgecolor='white', markersize=10)
    ]
    
    # NEU: Legende näher an der X-Achse (y=-0.08) und Schrift größer (fontsize=18)
    ax.legend(handles=custom_legend, bbox_to_anchor=(0.5, -0.08), loc='upper center', 
              ncol=3, frameon=True, shadow=True, fontsize=18)
    
    ax.set_axisbelow(True)
    plt.grid(axis='y', linestyle='--', alpha=0.6, color='gray') 
    
    plt.tight_layout(pad=2.0)
    
    if out_path:
        plt.savefig(out_path, format='png', dpi=300, bbox_inches='tight', pad_inches=0.3)
    else:
        plt.show()

if __name__ == '__main__':
    plot_sum(sum_path, out_path)