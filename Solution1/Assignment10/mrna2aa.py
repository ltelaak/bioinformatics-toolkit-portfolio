
import argparse
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--fasta", required = False)
args = parser.parse_args()
fasta = None
if args.fasta and args.fasta != '-':
    fasta  = open(args.fasta, "r")
else:
    fasta = sys.stdin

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


def mrna_to_aa(fasta_file):
    
    translations = []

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

    for header, mrna_seq in parse_fasta(fasta_file):

        mrna_seq = mrna_seq.upper()
        aa_seq = ''
        natural_mrna = True

        if len(mrna_seq) % 3 != 0:
            continue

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


translations = mrna_to_aa(fasta)
for header, aa_seq in translations:
    print(f">{header}\n{aa_seq}")

if args.fasta:
    fasta.close()    