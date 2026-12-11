#!/usr/bin/python3

from argparse import ArgumentParser
import os
from sklearn.model_selection import KFold, train_test_split

parser = ArgumentParser()

parser.add_argument('--mmseqs-fasta', dest='mmseqs_fasta', required=True, type=str)
parser.add_argument('--out-fasta', dest='out_fasta')

args = parser.parse_args()

mmseqs_fasta = args.mmseqs_fasta
out_fasta = args.out_fasta

with open(mmseqs_fasta, 'r') as in_file, open(out_fasta, 'w') as out_file:
    prev_line = ''
    print_seq = False
    for line in in_file:
        if print_seq:
            out_file.write(line)
            out_file.write('\n')
        print_seq = False
        if line == prev_line:
            out_file.write(line)
            print_seq = True
        prev_line = line