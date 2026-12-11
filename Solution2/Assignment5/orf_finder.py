#!/usr/bin/env python3

import os
import argparse
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument("--fasta", required = True)
parser.add_argument("--db" , required = False)
parser.add_argument("--output", required = False)
args = parser.parse_args()

#öffnen Dateien in Lesemodus
genome_fasta  = open(args.fasta, "r")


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


def find_orf(counter, header, sequence, strand):
    orf_list = []
    start = 0
    end = 0

    stop_codons = [ "TAA", "TAG", "TGA"]
    orf_base_header = header + "_"

    for frame in range(0,3):
        orf_parts = []
        # len(sequence) - 3 sorgt dafür dass der letztmögliche startindex für ein codon len(seq.)-3 ist 
        for i in range(frame, len(sequence)-2, 3):
            codon = sequence[i : i+3]
            
            if codon == "ATG" and not orf_parts:
                start = i
                orf_header = orf_base_header + str(counter)
                orf_parts.append(codon)

            elif codon in stop_codons and orf_parts:
                end = i
                orf_parts.append(codon)

                orf_seq = "".join(orf_parts)
                orf_list.append((header, orf_header, orf_seq, strand, start, end))
            
                counter += 1
                orf_parts = []
            
            else:
                if orf_parts:
                    orf_parts.append(codon)

    return orf_list, counter



def reverse_complement(seq):
    trans = str.maketrans('ATCGN', 'TAGCN')
    return seq.upper().translate(trans)[::-1]


genome_dict = {}
genome_header = ""
counter = 0

for header, seq in parse_fasta(genome_fasta):
        genome_header = header
        genome_dict[genome_header] = seq


sequence = genome_dict[genome_header].upper()

tupel1 = (orf_list1, counter) = find_orf(counter, genome_header, sequence, "+")
tupel2 = (orf_list2, counter) = find_orf(tupel1[1], genome_header, reverse_complement(sequence), "-")
orf_list = tupel1[0] + tupel2[0]

if args.output and args.output != "-":
    out_file = args.output
    for t in orf_list:    
        with open(out_file, 'a') as f:
            f.write((f">{t[1]}\n{t[2]}\n"))
else:
    for t in orf_list:
        print(f">{t[1]}\n{t[2]}")

if args.db:
    db = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"], port=int(os.getenv("DB_PORT", "3307")))
    cursor = db.cursor()  

    query1 = "INSERT INTO Sequenz(sequenz, art, quelle_db, quelle_id, organismus) VALUES(%s, %s, %s, %s, %s)"  
    cursor.execute("SELECT quelle_id FROM Sequenz WHERE quelle_id = %s", (genome_header, ))

    row = cursor.fetchone()
    if not row:
        cursor.execute(query1, (genome_dict[genome_header], "Genom", "in_house", genome_header, "Saccharomyces cerevisiae" ))
        genome_id = cursor.lastrowid
    else:
        cursor.execute("SELECT id FROM Sequenz WHERE quelle_id=%s LIMIT 1", (genome_header,))
        genome_id = cursor.fetchone()[0]    
    

    query2 = """INSERT INTO ORF2(orf_id, genome_id, strand, start, end)
                VALUES (%s, %s, %s, %s, %s)
            """
    

    for(header, orf_header, orf_seq, strand, start, end) in orf_list:
        cursor.execute("SELECT 1 FROM ORF WHERE orf_id = %s LIMIT 1", (orf_header,))
        if cursor.fetchone():
            continue
        cursor.execute(query2, (orf_header, genome_id, strand, start, end))

    db.commit()   

if args.fasta:
    genome_fasta.close()