def read_csv(file_path, sep=','):
    rows_with_header = []
    with open(file_path, "r") as f:
        header = f.readline().strip().split(sep)
        for line in f:
            entries = line.strip().split(sep)
            row_dict = dict(zip(header, entries))
            rows_with_header.append(row_dict)
    return rows_with_header

def read_csv_stdin(file_obj, sep=','):
    rows_with_header = []
    header = file_obj.readline().strip().split(sep)
    for line in file_obj:
        entries = line.strip().split(sep)
        row_dict = dict(zip(header, entries))
        rows_with_header.append(row_dict)
    return rows_with_header

def read_fasta(fasta):
    fasta_dict = dict()
    header = None
    for line in fasta:
        line = line.rstrip()
        if line.startswith('>'):
            header = line[1:]
            fasta_dict[header] = ''
        else:
            fasta_dict[header] += line
    return fasta_dict

def read_fasta(fasta_path):
    fasta_dict = dict()
    header = None
    with open(fasta_path, 'r') as fasta:
        for line in fasta:
            line = line.rstrip()
            if line.startswith('>'):
                header = line[1:]
                fasta_dict[header] = ''
            else:
                fasta_dict[header] += line
    return fasta_dict