#!/usr/bin/python3

from argparse import ArgumentParser
import urllib.request
import math
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


parser = ArgumentParser()

parser.add_argument('--id', dest='id', required=True)
parser.add_argument('--distance', dest="distance", required=True, type=int)
parser.add_argument('--type', dest="type", required=True)
parser.add_argument('--length', dest="length", required=True, type=int)
parser.add_argument('--contactmatrix', dest="c_matrix")

args = parser.parse_args()

pdb_id = args.id
contact_distance = args.distance
atom_type = args.type
seq_distance = args.length
c_matrix = args.c_matrix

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

def three_to_one_letter_code(three_letter_code):
    code_map = {
    'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C',
    'GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I',
    'LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P',
    'SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V'}
    if three_letter_code not in code_map:
        return None
    return code_map[three_letter_code]

def get_ss(chain, aa_index, helix_dict, sheet_dict):
    if chain in helix_dict and aa_index in helix_dict[chain]:
        return 'H'
    elif chain in sheet_dict and aa_index in sheet_dict[chain]:
        return 'E'
    else:
        return 'C'
    
def get_contacts(atom_id, atom_dict, contact_distance, seq_distance):
    local_atoms = dict()
    global_atoms = dict()
    rest_atoms = dict()
    atom_attr = atom_dict[atom_id]
    atom_chain, _, aa_index, coords1 = atom_attr

    for candidate_id, candidate_attr in atom_dict.items():
        if candidate_id == atom_id:
            continue
        candidate_chain, _, candidate_aa_index, coords2 = candidate_attr
        distance = math.dist(coords1, coords2)

        if distance < contact_distance:
            if abs(aa_index - candidate_aa_index) < seq_distance and atom_chain == candidate_chain: # Schaut, ob die beiden Aminosäuren auf der gleichen Kette und nah aneinander genug sind
                local_atoms[candidate_id] = distance
            else:
                global_atoms[candidate_id] = distance
        else:
            rest_atoms[candidate_id] = distance
    return local_atoms, global_atoms, rest_atoms

def parse_atom_and_update(line, atom_dict):
    atom_id = int(line[6:11]) # "Serial" number of atom
    aa = three_to_one_letter_code(line[17:20])
    chain = line[21]
    aa_index = int(line[22:26])
    x = float(line[30:38])
    y = float(line[38:46])
    z = float(line[46:54])
    coords = [x, y, z]
    atom_dict[atom_id] = [chain, aa, aa_index, coords]

def save_binary_matrix(contact_matrix_bin, all_residues):
    with open(f'{c_matrix}cmatrix_{pdb_id}_{contact_distance}_{atom_type}_{seq_distance}_bin.txt', 'a') as out_file:
        for line in contact_matrix_bin:
            out_file.write(str(line) + '\n')
    seq_list = [res[2] for res in all_residues]
    plt.figure(figsize=(10, 8))
    plt.imshow(contact_matrix_bin, cmap='Blues')
    plt.colorbar(label='Distance (Å)')
    plt.xticks(ticks=range(len(seq_list)), labels=seq_list, fontsize=3)
    plt.yticks(ticks=range(len(seq_list)), labels=seq_list, fontsize=3)
    plt.savefig(f'{c_matrix}cmatrix_{pdb_id}_{contact_distance}_{atom_type}_{seq_distance}_bin_heatmap.png', format='png', dpi=300)
    plt.close()
    # plt.imshow(contact_matrix_bin, cmap='Blues')
    # plt.savefig(f'{c_matrix}cmatrix_{pdb_id}_{contact_distance}_{atom_type}_{seq_distance}_bin_heatmap.png', format='png', dpi=300)

def save_distance_heatmap(contact_matrix_heat, all_residues):
    plt.imshow(contact_matrix_heat, cmap='Blues')
    plt.colorbar(label='Distance (Å)')
    plt.savefig(f'{c_matrix}cmatrix_{pdb_id}_{contact_distance}_{atom_type}_{seq_distance}_heatmap.png', format='png', dpi=300)
    plt.close()
    # seq_list = [res[2] for res in all_residues]
    # plt.figure(figsize=(10, 8))
    # plt.imshow(contact_matrix_heat, cmap='Blues')
    # plt.colorbar(label='Distance (Å)')
    # plt.xticks(ticks=range(len(seq_list)), labels=seq_list, fontsize=3)
    # plt.yticks(ticks=range(len(seq_list)), labels=seq_list, fontsize=3)
    # plt.savefig(f'{c_matrix}cmatrix_{pdb_id}_{contact_distance}_{atom_type}_{seq_distance}_heatmap.png', format='png', dpi=300)

def fill_matrix_row(contacts, atom_dict, res_to_matrix_idx, row_bin, row_heat, update_binary=True):
    for atom_id, distance in contacts.items():
        attr = atom_dict[atom_id]
        chain, aa, aa_index, _ = attr
        idx = res_to_matrix_idx[(chain, aa_index, aa)]
        if update_binary:
            row_bin[idx] = 1
        row_heat[idx] = distance

def update_contact_matrices(contact_matrix_bin, contact_matrix_heat, res_to_matrix_idx, atom_dict, atom_attr, local_atoms, global_atoms, rest_atoms):
    chain, aa, aa_index, _ = atom_attr
    row_idx = res_to_matrix_idx[(chain, aa_index, aa)]
    row_bin = contact_matrix_bin[row_idx]
    row_heat = contact_matrix_heat[row_idx]
    
    fill_matrix_row(local_atoms, atom_dict, res_to_matrix_idx, row_bin, row_heat, update_binary=True)
    fill_matrix_row(global_atoms, atom_dict, res_to_matrix_idx, row_bin, row_heat, update_binary=True)
    fill_matrix_row(rest_atoms, atom_dict, res_to_matrix_idx, row_bin, row_heat, update_binary=False)

def compute_and_create_output(atom_dict, helix_dict, sheet_dict, all_residues, contact_distance, atom_type, seq_distance, c_matrix):
    out_string = 'chain\tpos\tserial\taa\tss\tglobal\tlocal\n'

    if c_matrix:
        res_to_matrix_idx = {res : i for i, res in enumerate(all_residues)}
        matrix_size = len(all_residues)
        contact_matrix_bin = [[0] * matrix_size for _ in range(matrix_size)]
        contact_matrix_heat = [[0] * matrix_size for _ in range(matrix_size)]

    for atom_id, atom_attr in atom_dict.items():
        local_atoms, global_atoms, rest_atoms = get_contacts(atom_id, atom_dict, contact_distance, seq_distance)

        if c_matrix:
            update_contact_matrices(contact_matrix_bin, contact_matrix_heat, res_to_matrix_idx, atom_dict, atom_attr, local_atoms, global_atoms, rest_atoms)

        chain, aa, aa_index, _ = atom_attr
        ss = get_ss(chain, aa_index, helix_dict, sheet_dict)

        row = f'{chain}\t{aa_index}\t{atom_id}\t{aa}\t{ss}\t{len(global_atoms)}\t{len(local_atoms)}\n'
        out_string += row

    print(out_string)

    out_sscc = f'{PROJECT_ROOT}/Solution2/Assignment11/{pdb_id}_{contact_distance}_{atom_type}_{seq_distance}.sscc'
    with open(out_sscc, 'w') as out_file:
        out_file.write(out_string)

    if c_matrix:
        save_binary_matrix(contact_matrix_bin, all_residues)
        save_distance_heatmap(contact_matrix_heat, all_residues)

def run_pipeline(pdb_id, contact_distance, atom_type, seq_distance, c_matrix):
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"

    helix_dict = dict() # Speichert, welche Indices welcher Kette Teil einer Helix sind
    sheet_dict = dict() # Speichert, welche Indices welcher Kette Teil eines Sheets sind
    atom_dict = dict() # Speichert Information über Atome im Format atom_id: [chain, aa, aa_index, [x, y, z]]
    all_residues = list() # Liste aller Aminosäuren im Protein (Aminosäuresequenz) im Format (chain, aa_index, aa) --> Für Heatmap

    # Teil 1: PDB Einlesen und Parsen
    with urllib.request.urlopen(url) as pdb_data:
        for line in pdb_data:
            line = line.decode('utf-8')
            if line.startswith('ENDMDL'): # Hört auf, einzulesen, wenn Model 1 fertig eingelesen wurde
                break
            elif line.startswith('HELIX'): # Parsed HELIX Zeile und updated helix_dict
                add_helix_ranges(line, helix_dict)
            elif line.startswith('SHEET'): # Parsed SHEET Zeile und updated sheet_dict
                add_sheet_ranges(line, sheet_dict)
            elif line.startswith('ATOM'): # Verarbeitet ATOM Zeilen
                chain = line[21] # Kette, in der sich das Atom befindet
                aa_index = int(line[22:26]) # Index der Aminosäure in Kette
                aa = three_to_one_letter_code(line[17:20]) # Aminosäure, zu der das Atom gehört
                res_tuple = (chain, aa_index, aa) # Dient zur eindeutigen Identifikation der Aminosäuren

                if res_tuple not in all_residues:
                    all_residues.append(res_tuple)

                temp_atom_type = line[12:16].strip()
                if temp_atom_type != atom_type: # Verarbeitet Zeile nur, wenn auch der vorgegebene Atom Typ angeschaut wird
                    continue
                parse_atom_and_update(line, atom_dict) # Updated das atom_dict Atom um Atom (welches die Anforderungen erfüllt)
    
    # Teil 2: Output generieren und ausgeben
    compute_and_create_output(atom_dict, helix_dict, sheet_dict, all_residues, contact_distance, atom_type, seq_distance, c_matrix)

run_pipeline(pdb_id, contact_distance, atom_type, seq_distance, c_matrix)