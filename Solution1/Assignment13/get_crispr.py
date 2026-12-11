#!/usr/bin/env python3
import argparse

import re


parser = argparse.ArgumentParser()
parser.add_argument('--fasta', type=argparse.FileType('r'))
args = parser.parse_args()

def parse_Fasta(filename):
    solution={}
    current_header=None
    for line in filename:
        line=line.strip() #entfernt whitespace am Anfang und Ende der Zeile
        if line.startswith('>'): #schneidet > ab
            current_header=line[1:]
            solution[current_header]='' # neuer eintrag im dict mit leerem string , da heuder gelesen wurde     
        else:        
            solution[current_header]=solution[current_header]+line #falls kein neuer header, hänge seqenz an

    return solution

def find_crispr(seq):
    result=[]
    for i in range(len(seq)-22): #jede startsequenz (letzte bei len-23)
        kmer=seq[i:i+23]
        if kmer[-2:]=='GG':
            result.append((i+1,kmer))#i+1 ist position, da i bei 0 beginnt
    return result

def main():
    fasta_dict=parse_Fasta(args.fasta)
    for header, seq in fasta_dict.items():
        crpr=find_crispr(seq)
        for pos, kmer in crpr:
            print(f'>{header}\t{pos}')
            print(kmer)

main()
        

    