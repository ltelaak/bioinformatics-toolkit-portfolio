#!/usr/bin/python3

from argparse import ArgumentParser
import os

parser = ArgumentParser()

parser.add_argument('--seclib', dest='seclib_path', required=True)
parser.add_argument('--fasta', dest='fasta_path', required=True)

args = parser.parse_args()

seclib_path = args.seclib_path
fasta_path = args.fasta_path

with open(seclib_path, 'r') as in_file, open(fasta_path, 'w') as out_file:
    for line in in_file:
        if line.startswith('>'):
            out_file.write(f'>{line[1:]}')
        elif line.startswith('AS'):
            out_file.write(line[3:])
        elif len(line.strip()) == 0:
            out_file.write('\n')