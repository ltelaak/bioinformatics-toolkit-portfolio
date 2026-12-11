#!/usr/bin/python3

from argparse import ArgumentParser
import os

parser = ArgumentParser()

parser.add_argument('--fasta', dest='fasta_path', required=True)
parser.add_argument('--ref', dest='ref_path', required=True)
parser.add_argument('--out', dest='out_path', required=True)

args = parser.parse_args()

fasta_path = args.fasta_path
ref_path = args.ref_path
out_path = args.out_path

with open(fasta_path, 'r') as fasta:
    id_set = set()
    for line in fasta:
        if line.startswith('>'):
            id_set.add(line[1:].strip())

with open(ref_path, 'r') as seclib, open(out_path, 'w') as out:
    take_rec = False
    for line in seclib:
        if line.startswith('>'):
            if line[1:].strip() in id_set:
                out.write(line)
                take_rec = True
                continue
            else: 
                take_rec = False
        if take_rec:
            out.write(line)