import argparse
import sys

import urllib.request

parser=argparse.ArgumentParser()
parser.add_argument('--id', dest='id_list', required=True, nargs='+')
parser.add_argument('--output', type=str)

def download_pdb(pdb_id):
    url=f"https://files.rcsb.org/download/{pdb_id}.pdb"
    with urllib.request.urlopen(url) as data:
        return data.read().decode('utf-8').splitlines()

def pdb_to_seclib(pdb, pdb_id):
    helix_dict = dict()
    sheet_dict = dict()
    seqs_per_chain = {}

    for line in pdb:
        if line.startswith('HEADER'):
            pdb_id = line[62:66]
        elif line.startswith('ATOM'):
            break
        elif line.startswith("SEQRES"):
            chain = line[11]
            aa_list_3_letter = line[19:70].split()
            aa_list = [aa_3_to_1(aa) for aa in aa_list_3_letter]
            if chain in seqs_per_chain:
                seqs_per_chain[chain].extend(aa_list)
            else:
                seqs_per_chain[chain] = aa_list
        elif line.startswith('HELIX'): # Parsed HELIX Zeile und updated helix_dict
            add_helix_ranges(line, helix_dict)
        elif line.startswith('SHEET'): # Parsed SHEET Zeile und updated sheet_dict
            add_sheet_ranges(line, sheet_dict)
    return get_secondary_structure_seq(helix_dict, sheet_dict, seqs_per_chain, pdb_id)

def get_secondary_structure_seq(helix_dict, sheet_dict, seqs_per_chain, pdb_id):
    ss_per_chain = {chain: ['C'] * len(aa_list) for chain, aa_list in seqs_per_chain.items()}
    
    for chain, ss_seq in ss_per_chain.items():
        for idx in range(1, len(ss_seq) + 1):
            ss_seq[idx - 1] = idx_to_ss(chain, idx, helix_dict, sheet_dict)
    
    out_seqs = ''
    for chain, ss_seq_list in ss_per_chain.items():
        seq_list = seqs_per_chain[chain]
        if chain == ' ':
            out_seqs += f'>{pdb_id}\nAS {"".join(seq_list)}\nSS {"".join(ss_seq_list)}\n\n'
        else:
            out_seqs += f'>{pdb_id}_{chain}\nAS {"".join(seq_list)}\nSS {"".join(ss_seq_list)}\n\n'
    return out_seqs

def idx_to_ss(chain, aa_index, helix_dict, sheet_dict):
    if chain in helix_dict and aa_index in helix_dict[chain]:
        return 'H'
    elif chain in sheet_dict and aa_index in sheet_dict[chain]:
        return 'E'
    else:
        return 'C'
    
def add_helix_ranges(line, helix_dict):
    chain = line[19] # Kette, in der sich die momentane Helix befindet
    start_idx = int(line[21:25]) # Startindex (Aminosäure) der Helix
    end_idx = int(line[33:37]) # Endindex der Helix
    aa_index_range = list(range(start_idx, end_idx + 1)) # Liste aller Indices (der Aminosäuren), die sich in der Helix befindet
    # Hinzufügen der momentanen Helix Indices in helix_dict für diese Kette
    if chain in helix_dict:
        helix_dict[chain].extend(aa_index_range)
    else:
        helix_dict[chain] = aa_index_range

def add_sheet_ranges(line, sheet_dict):
    chain = line[21] # Kette, in der sich die momentane Helix befindet
    start_idx = int(line[22:26]) # Startindex (Aminosäure) der Helix
    end_idx = int(line[33:37]) # Endindex der Helix

    aa_index_range = list(range(start_idx, end_idx + 1)) # Liste aller Indices (der Aminosäuren), die sich in der Helix befindet
    # Hinzufügen der momentanen Helix Indices in helix_dict für diese Kette
    if chain in sheet_dict:
        sheet_dict[chain].extend(aa_index_range)
    else:
        sheet_dict[chain] = aa_index_range

def aa_3_to_1(aa):
    aa_map = {
        'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C',
        'GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I',
        'LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P',
        'SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V'}
    if aa not in aa_map:
        return 'X'
    return aa_map[aa]


args = parser.parse_args()
id_list = args.id_list
output = args.output

with open(output, 'a') as output:
    for pdb_id in id_list:
        pdb = download_pdb(pdb_id)
        seclib_out = pdb_to_seclib(pdb, pdb_id)
        output.write(seclib_out)