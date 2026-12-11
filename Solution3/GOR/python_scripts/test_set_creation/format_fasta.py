#!/usr/bin/python3

from argparse import ArgumentParser
import os

parser = ArgumentParser()

parser.add_argument('--fasta', dest='fasta_path', required=True)

args = parser.parse_args()

fasta_path = args.fasta_path

tmp_path = fasta_path + '.tmp'

with open(fasta_path, 'r') as in_file, open(tmp_path, 'w') as out_file:
    for line in in_file:
        if line.startswith('>'):
            out_file.write(f'>{line[2:]}')
        else:
            out_file.write(line)

os.replace(tmp_path, fasta_path)
