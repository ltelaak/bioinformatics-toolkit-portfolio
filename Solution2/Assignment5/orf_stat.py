#!/usr/bin/env python3

import argparse
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument("--fasta", required = True)
parser.add_argument("--histogram" , required = False)
parser.add_argument("--lower", required = True)
parser.add_argument("--upper", required = True)
parser.add_argument("--bin_size", required = True)

args = parser.parse_args()

hist_outfile = None
orf_file  = open(args.fasta, "r")

if args.histogram and args.histogram != "-":
    hist_outfile = args.histogram

lower = int(args.lower)
upper = int(args.upper)
bin_size = int(args.bin_size)

def parse_fasta(file):
    header=None
    sequence = []
    for line in file:
        if line.startswith('>'):
            if header is not None: #damit bei zeile 1 nicht nach der vorherigen sequenz gesucht wird wegen yield
                yield (header, ''.join(sequence))
                sequence=[] #für die nächste sequenz leeren
            header = line[1:].strip()
        else:
            sequence.append(line.strip())
    yield(header, ''.join(sequence))#für die letzte sequenz


def allowed_characters(seq):
    allowed = set('ACGU')
    for char in seq:
        if char not in allowed:
            return False
    return True
def orf_to_protein(file):
    mrna_seq = ""
    genome_header = ""
    genome_dict = {}
    translations = []

    for header, seq in parse_fasta(file):
        aa_seq = ""
        mrna_seq = seq.upper().replace('T', 'U')

        #von KI generierte Tabelle 
        CODON_TABLE = {
        "UUU": "F", "UUC": "F",
        "UUA": "L", "UUG": "L", "CUU": "L", "CUC": "L", "CUA": "L", "CUG": "L",
        "AUU": "I", "AUC": "I", "AUA": "I",
        "AUG": "M",
        "GUU": "V", "GUC": "V", "GUA": "V", "GUG": "V",

        "UCU": "S", "UCC": "S", "UCA": "S", "UCG": "S", "AGU": "S", "AGC": "S",
        "CCU": "P", "CCC": "P", "CCA": "P", "CCG": "P",
        "ACU": "T", "ACC": "T", "ACA": "T", "ACG": "T",
        "GCU": "A", "GCC": "A", "GCA": "A", "GCG": "A",

        "UAU": "Y", "UAC": "Y",
        "CAU": "H", "CAC": "H",
        "CAA": "Q", "CAG": "Q",
        "AAU": "N", "AAC": "N",
        "AAA": "K", "AAG": "K",
        "GAU": "D", "GAC": "D",
        "GAA": "E", "GAG": "E",

        "UGU": "C", "UGC": "C",
        "UGG": "W",

        "CGU": "R", "CGC": "R", "CGA": "R", "CGG": "R", "AGA": "R", "AGG": "R",
        "GGU": "G", "GGC": "G", "GGA": "G", "GGG": "G",

        "UAA": "*", "UAG": "*", "UGA": "*",
        }
        
        if len(mrna_seq) % 3 == 0 and allowed_characters(mrna_seq):

            natural_mrna = True
            
            for i in range(0, len(mrna_seq), 3):

                codon = mrna_seq[i:i+3]

                if codon in CODON_TABLE:
                    aa = CODON_TABLE[codon]
                    if aa == '*':
                        break
                    aa_seq += aa
                else:
                    natural_mrna = False
                    break

            if natural_mrna:
                translations.append((header, aa_seq))        
            
    return translations


def get_length_counts(file, lower, upper):
    # dict mit jeder möglichen aaseq länge und dem count wie viele orfs so lang sind
    length_count = {}

    for header, seq in parse_fasta(file):
        if len(seq) % 3 != 0: 
            continue
        # ganzzahldivision (anzahl voller codons)
        aa_len = len(seq) // 3   
    
        if lower <= aa_len <= upper:
            length_count[aa_len] = length_count.get(aa_len, 0) + 1
            
    return length_count       

def plot_histogram(length_count, bin_size, lower, upper, histo_outfile):
    # Erstellt alle Bins (Intervalle) von lower bis upper in Schritten von bin_size
    binned = {b: 0 for b in range(lower, upper + 1, bin_size )}

    # Iteriert über jedes ORF und berechnet, zu welchem Bin sie gehört, und addiert die Häufigkeit in diesen Bin.
    for length, count in length_count.items():
        if lower <= length and length <= upper:
            b = lower + ((length - lower) // bin_size) * bin_size
            binned[b] += count

    plt.bar(list(binned.keys()), list(binned.values()), width=bin_size, edgecolor = "black", linewidth = 1, align="edge")
    plt.title("Anzahl an Orfs, welche für eine AA seq. mit bestimmter Länge codieren\n(bei einer zufälligen Sequenz mit 39,27 Prozent GC Gehalt)")
    plt.xlabel(f"ORF-Länge (AA), Bin-Größe {bin_size}")
    plt.ylabel("Anzahl ORFs")
    
    if histo_outfile == "-":
        plt.show()
    else:
        plt.savefig(histo_outfile)

        
length_count = get_length_counts(orf_file, lower, upper )

if hist_outfile:
    plot_histogram(length_count, bin_size, lower, upper, hist_outfile)
else:
    plot_histogram(length_count, bin_size, lower, upper, "-")    