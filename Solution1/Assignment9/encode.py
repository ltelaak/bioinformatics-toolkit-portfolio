#!/usr/bin/python3
import argparse
import os

parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True, type=argparse.FileType("r"))
parser.add_argument("--output", required=True)
args = parser.parse_args()

output_dir = os.path.abspath(args.output)
outfile_data_type_counts = os.path.join(output_dir, "exptypes.tsv")
outfile_antibody_count = os.path.join(output_dir, "antibodies.tsv")
outfile_chip_and_rna_seq = os.path.join(output_dir, "chip_rna_seq.tsv")

def read_csv(file_obj):    #aus utils.py
    rows_with_header = []
    header = file_obj.readline().strip().split(",")
    for line in file_obj:
        entries = line.strip().split(",")
        row_dict = dict(zip(header, entries))
        rows_with_header.append(row_dict)
    return rows_with_header

#teil1 data type counter
with args.input as file:        
    experiment_list = read_csv(file)

data_types = dict()
for row in experiment_list:
    if row.get("Data_Type"):
        if row.get("Data_Type") not in data_types:
            data_types[row.get("Data_Type")] = 1
        else:
            data_types[row.get("Data_Type")] += 1

with open(outfile_data_type_counts, "w") as f:
    for data_type, count in data_types.items():
        f.write(f"{data_type}\t{count}\n")
        
#teil2 Pro Zellinie also ("Cell_Type") wie viele verschiedene Antibody gibt es auch 0 ist eine antwort und bei allen experimenten prüfen
cell_types = set()
chip_seq_rows = []
for row in experiment_list:
    if row.get("Cell_Type"):
        cell_types.add(row.get("Cell_Type"))
    if row.get("Data_Type") == "ChIP-seq":
        chip_seq_rows.append(row)

chip_seq_antibodies = dict()
for row in chip_seq_rows:
    cell_type = row.get("Cell_Type")
    experimental_factor = row.get("Experimental_Factors")
    experiment_factor_list = experimental_factor.split(" ")
    for factor in experiment_factor_list:
        if factor.startswith("Antibody="):
            antibody = factor.split("=")[1]
            if cell_type not in chip_seq_antibodies:
                chip_seq_antibodies[cell_type] = set()
            chip_seq_antibodies[cell_type].add(antibody)
            

cell_type_antibody_counts = dict()               
for cell_type in cell_types:
    count = len(chip_seq_antibodies.get(cell_type, set()))
    cell_type_antibody_counts[cell_type] = count

with open(outfile_antibody_count, "w") as f:
    for cell_type in cell_type_antibody_counts:
        f.write(f"{cell_type}\t{cell_type_antibody_counts[cell_type]}\n")

#teil3 celltype mit chip seq und rna seq miot H3K27me3 ausgabe ist celltype plsu dcc nummer fur chip und rna seq plus header mit cell line RNAseq Accession und ChIPseq Accession
cell_types_chip_seq_DCC = dict()
cell_types_rna_seq_DCC = dict()
cell_types_DCC_both = dict()

for row in experiment_list:
    experimental_factor = row.get("Experimental_Factors")
    experiment_factor_list = experimental_factor.split(" ")
    for factor in experiment_factor_list:
        if factor.startswith("Antibody="):
            antibody = factor.split("=")[1]
            if antibody == "H3K27me3":
                if row.get("Cell_Type"):
                    if row.get("Data_Type") == "ChIP-seq":
                        if row.get("DCC_Accession") == "":
                            if row.get("Cell_Type") not in cell_types_chip_seq_DCC:
                                cell_types_chip_seq_DCC[row.get("Cell_Type")] = []
                            continue
                        elif row.get("Cell_Type") not in cell_types_chip_seq_DCC:
                            cell_types_chip_seq_DCC[row.get("Cell_Type")] = []
                        cell_types_chip_seq_DCC[row.get("Cell_Type")].append(row.get("DCC_Accession"))
for row in experiment_list:
    if row.get("Cell_Type") in cell_types_chip_seq_DCC and row.get("Data_Type") == "RNA-seq":
        if row.get("DCC_Accession") == "":
            if row.get("Cell_Type") not in cell_types_rna_seq_DCC:
                cell_types_rna_seq_DCC[row.get("Cell_Type")] = []
            continue
        elif row.get("Cell_Type") not in cell_types_rna_seq_DCC:
            cell_types_rna_seq_DCC[row.get("Cell_Type")] = []
        cell_types_rna_seq_DCC[row.get("Cell_Type")].append(row.get("DCC_Accession"))
for cell_type in cell_types_chip_seq_DCC:
    if cell_type in cell_types_rna_seq_DCC:
        cell_types_DCC_both[cell_type] = (cell_types_chip_seq_DCC[cell_type], cell_types_rna_seq_DCC[cell_type])


with open(outfile_chip_and_rna_seq, "w") as f:
    f.write("cell line\tRNAseq Accession\tChIPseq Accession\n")
    for cell_type in cell_types_DCC_both:
        sortet_chip_seq_DCC = sorted(cell_types_DCC_both[cell_type][0])
        sorted_rna_seq_DCC = sorted(cell_types_DCC_both[cell_type][1])
        f.write(f"{cell_type}\t{','.join(sorted_rna_seq_DCC)}\t{','.join(sortet_chip_seq_DCC)}\n")
