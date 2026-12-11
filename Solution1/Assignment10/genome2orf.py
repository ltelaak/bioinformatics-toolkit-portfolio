
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--organism", required = True)
parser.add_argument("--features", required = True)
args = parser.parse_args()
#öffnen Dateien in Lesemodus
genome_fasta  = open(args.organism, "r")
feature_table = open(args.features, "r")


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




def parse_table(file): 
    cds_list = []

    for line in file:
        if line.startswith('#'):
            continue
        else: 
            l = line.strip().split('\t')
            if l[0] == 'CDS':

                cds_dict = {}

                cds_dict['locus_tag'] = l[16]
                cds_dict['start'] = int(l[7])
                cds_dict['end'] = int(l[8])
                cds_dict['strand'] = l[9]
                cds_dict['accession'] = l[6]

                cds_list.append(cds_dict)

    return cds_list


def extract_orfs(fasta_file, table_file):
    cds_list = parse_table(table_file)
    orfs = []
    genome_dict = {}

    for header, sequence in parse_fasta(fasta_file):
        header = header.split()[0]
        genome_dict[header] = sequence

    for cds in cds_list:
        accession = cds['accession']
        if accession not in genome_dict:
            continue
        else:
            genome_seq = genome_dict[accession]
            start = cds['start'] - 1
            end = cds['end']
            strand = cds['strand']
            locus_tag = cds['locus_tag']

            if(start < 0 or end > len(genome_seq) or start >= end):
                continue

            if strand == '+':
                orf_seq = genome_seq[start:end]
                orfs.append((locus_tag, orf_seq))
            else:
                orf_seq = reverse_complement(genome_seq[start:end])
                orfs.append((locus_tag, orf_seq))
    return orfs                    
                    
 
def reverse_complement(seq):
    complement = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}
    reverse = ""
    for base in seq.upper():
        if base in complement:
            reverse = complement[base] + reverse
        else:
            reverse = base + reverse    
    return reverse


orfs = extract_orfs(genome_fasta, feature_table)
for locus_tag, sequence in orfs:
    print(f">{locus_tag}\n{sequence}")

if args.organism:
    genome_fasta.close()
if args.features:
    feature_table.close()
