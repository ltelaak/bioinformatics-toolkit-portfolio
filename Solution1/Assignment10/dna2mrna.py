import argparse
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--fasta", required = False)
args = parser.parse_args()
fasta = None
if args.fasta and args.fasta != '-':
    #öffnen fasta in Lesemodus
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


def allowed_characters(seq):
    allowed = set('ACGU')
    for char in seq:
        if char not in allowed:
            return False
    return True


for header, sequence in parse_fasta(fasta):
        sequence = sequence.upper().replace('T', 'U')
        if len(sequence) % 3 == 0 and allowed_characters(sequence):
            print(f">{header}\n{sequence}")


if args.fasta:
    fasta.close()