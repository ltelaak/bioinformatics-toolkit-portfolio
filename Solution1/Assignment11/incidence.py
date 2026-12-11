#!/usr/bin/env python3
#wegen abgabeserver
import re
import argparse

parser=argparse.ArgumentParser()

parser.add_argument("--sequence", nargs='+')#da mehrere sequenzen möglich sind, wird eine liste von sequenzen erwartet
parser.add_argument("--genome",type=argparse.FileType('r')) #teilweise aus prosite task übernommen
args=parser.parse_args()



def read_genome(filename):#für nur eine file
    genome = ''.join('X' if line.startswith('>') 
                         else line.strip() 
                         for line in filename).upper() 
    return genome

def pat_in_sequence(genome,pattern): #findall recht nicht wegen überlappenden matches, daher lookahead
    return len(re.findall('(?={})'.format(pattern), genome))#loockahead sucht pattern an aktueller pos. wenn gefunden, +1 weiter

def main():
    genome = read_genome(args.genome)
    patterns = args.sequence
    for pattern in patterns:
        count = pat_in_sequence(genome, pattern)
        print(f"{pattern}: {count}")

main()
    
    
#python3 incidence.py --sequence ACG --genome "Data/genome_files/Helicobacter_orfs.fna"
