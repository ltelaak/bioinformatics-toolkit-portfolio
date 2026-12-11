
import re
from dotenv import load_dotenv
load_dotenv()
import os
Sequences=['CTAG','CG','AACCCTGTC','ATG']

def read_genome(filename): #anders als incidence, da mehrere sequenzen. man will keinen header drin haben
    with open(filename) as f:
    
        genome = ''.join('X' if line.startswith('>') 
                         else line.strip() 
                         for line in f).upper() 
    return genome

def nuc_frequencies(genome):
    freqs={}
    for nuc in 'ACGT':
        freqs[nuc]=genome.count(nuc)/(len(genome)-genome.count('X'))#relative häufigkeiten
    return freqs

def expected_seq_freq_unifrm(genome,pattern):#sowohl häufigkeiten für 1/4 als auch echt
    n=len(genome)-genome.count('X') 
    m=len(pattern)

    exp_uniform= n* (0.25)**m #expected freq von pattern bei 1/4 häufigkeiten
    return exp_uniform
def expected_seq_freq_specific(genome,pattern,freqs):
    n=len(genome)-genome.count('X')
    m=len(pattern)
    exp_rH=n
    for nuc in pattern:
        exp_rH*=freqs[nuc] #expected freq von pattern bei echten häufigkeiten

    return exp_rH

def pat_in_sequence(genome,pattern): #aus incidence.py
    return len(re.findall('(?={})'.format(pattern), genome))

def main():
    genomes= {'Mycobacterium tuberculosis': os.environ["MYCOBACTERIUM_FASTA"],
              'Mensch, Chromosom 8': os.environ["HUMAN_CHR8_FASTA"]}
    for name, path in genomes.items():
        genome= read_genome(path)
        freqs= nuc_frequencies(genome)
        print(f"{name}")

        print(f"A: {freqs['A']*100:.2f}%\tC: {freqs['C']*100:.2f}%\tG: {freqs['G']*100:.2f}%\tT: {freqs['T']*100:.2f}%")
        for pattern in Sequences:#meint alle elemente der liste Sequences
            exp_uniform= expected_seq_freq_unifrm(genome,pattern)
            exp_specific= expected_seq_freq_specific(genome,pattern,freqs)
            inc= pat_in_sequence(genome,pattern)
            fc= inc/exp_specific if exp_specific > 0 else 0
            print(f"{pattern}:\t{round(exp_uniform)}\t{round(exp_specific)}\t{inc}\t{fc:.1f}")

        print()
        
main()