import argparse
import urllib.request
import sys

parser = argparse.ArgumentParser()
parser.add_argument('--id', dest='id_list', required=True, nargs='+',
                    help='PDB-IDs mit Chain, 5-stellig (z.B. 1abcA 2xyzB)')
parser.add_argument('--seqlib', required=True, help='Ausgabe-Seqlib-Datei (id:sequence)')
parser.add_argument('--pairs',  required=True, help='Ausgabe-Pairs-Datei (id1 id2)')
args = parser.parse_args()

AA_MAP = {
    'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C',
    'GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I',
    'LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P',
    'SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V'
}

def aa_3_to_1(aa):
    return AA_MAP.get(aa.upper(), 'X')

def download_pdb(pdb_id):
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    
    with urllib.request.urlopen(url) as resp:
        return resp.read().decode('utf-8').splitlines()
    

def parse_seqres(pdb_lines, target_chain):
    """Liest SEQRES-Einträge für eine bestimmte Chain."""
    seqs = {}
    for line in pdb_lines:
        if line.startswith('ATOM'):
            break
        if line.startswith('SEQRES'):
            chain = line[11]
            aas   = [aa_3_to_1(a) for a in line[19:70].split()]
            seqs.setdefault(chain, []).extend(aas)
    if target_chain == '':
        # keine Chain angegeben → erste nehmen
        if seqs:
            chain = list(seqs.keys())[0]
            return ''.join(seqs[chain])
        return None
    return ''.join(seqs[target_chain]) if target_chain in seqs else None


entries = {}
for raw_id in args.id_list:
    raw_id = raw_id.strip()
    pdb_id = raw_id[:4]
    chain  = raw_id[4:] if len(raw_id) > 4 else ''
    entry_id = f"{pdb_id}_{chain}" if chain else pdb_id

    lines = download_pdb(pdb_id)
    seq   = parse_seqres(lines, chain)

    if seq:
        entries[entry_id] = seq
    else:
        print(f"[WARN] Keine Sequenz für {raw_id} (Chain '{chain}')", file=sys.stderr)

if not entries:
    print("[ERROR] Keine Sequenzen gefunden.", file=sys.stderr)
    sys.exit(1)

# Seqlib schreiben: id:sequence
with open(args.seqlib, 'w') as f:
    for entry_id, seq in entries.items():
        f.write(f"{entry_id}:{seq}\n")

# Pairs schreiben
ids = list(entries.keys())
with open(args.pairs, 'w') as f:
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            f.write(f"{ids[i]} {ids[j]}\n")

print(f"Seqlib: {args.seqlib} ({len(entries)} Einträge)")
print(f"Pairs:  {args.pairs} ({len(ids)*(len(ids)-1)//2} Paare)")
