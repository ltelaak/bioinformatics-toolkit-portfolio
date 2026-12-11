#!/usr/bin/python3

from argparse import ArgumentParser
import os

parser = ArgumentParser()

parser.add_argument('--fasta', dest='fasta_path', required=True)
parser.add_argument('--exclude', dest='excl_path', required=True)
parser.add_argument('--out-fasta', dest='out_fasta_path', required=True)

args = parser.parse_args()

fasta_path = args.fasta_path
excl_path = args.excl_path
out_path = args.out_fasta_path

with open(excl_path, 'r') as excl_file:
    excl_ids = set()
    for pdb_id in excl_file:
        excl_ids.add(pdb_id.strip())

with open(fasta_path, 'r') as in_file, open(out_path, 'w') as out_file:
    excl_curr = False
    for line in in_file:
        if line.startswith('>'):
            if line[1:].strip() not in excl_ids:
                excl_curr = False
                out_file.write(line)
                continue
            else:
                excl_curr = True
                continue
        if not excl_curr:
            out_file.write(line)