from argparse import ArgumentParser
import urllib.request
import matplotlib.pyplot as plt

parser = ArgumentParser()

parser.add_argument('--url', dest='url', required=True)
parser.add_argument('--out', dest="out_path", required=True)
args = parser.parse_args()

url = args.url
out_path = args.out_path

with urllib.request.urlopen(url) as plot_data:
    lines = plot_data.read().decode('utf-8').splitlines()
    lines = [line for line in lines if (not line.startswith('#'))]
    column_2 = []
    column_3 = []
    for line in lines:
        if line == '':
            plt.plot(column_2, column_3)
            column_2 = []
            column_3 = []
            continue
        column_2.append([float(line.split(' ')[1])])
        column_3.append([float(line.split(' ')[2])])
plt.savefig(out_path)