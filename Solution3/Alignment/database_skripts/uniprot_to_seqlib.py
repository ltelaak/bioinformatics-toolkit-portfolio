import argparse
import urllib.request
import sys

parser = argparse.ArgumentParser()
parser.add_argument('--ac', dest='ac_list', required=True, nargs='+',
                    help='UniProt Accession Numbers (z.B. P12345 Q9Y6K9)')
parser.add_argument('--seqlib', required=True, help='Ausgabe-Seqlib-Datei (id:sequence)')
parser.add_argument('--pairs',  required=True, help='Ausgabe-Pairs-Datei (id1 id2)')
args = parser.parse_args()


def fetch_uniprot(ac):
    url = f"https://rest.uniprot.org/uniprotkb/{ac}.fasta"
    try:
        with urllib.request.urlopen(url) as resp:
            lines = resp.read().decode('utf-8').splitlines()
    except Exception as e:
        print(f"[WARN] Fehler bei {ac}: {e}", file=sys.stderr)
        return None, None
    # Header: >sp|P12345|GENE_HUMAN ...  oder  >tr|...
    header = lines[0]
    parts  = header.split('|')
    ac_out = parts[1] if len(parts) >= 2 else ac
    seq    = ''.join(l.strip() for l in lines[1:] if not l.startswith('>'))
    return ac_out, seq


entries = {}
for ac in args.ac_list:
    ac_id, seq = fetch_uniprot(ac)
    if seq:
        entries[ac_id] = seq
    else:
        print(f"[WARN] Keine Sequenz für {ac}", file=sys.stderr)

if not entries:
    print("[ERROR] Keine Sequenzen gefunden.", file=sys.stderr)
    sys.exit(1)

# Seqlib schreiben: id:sequence
with open(args.seqlib, 'w') as f:
    for entry_id, seq in entries.items():
        f.write(f"{entry_id}:{seq}\n")

# Pairs schreiben: alle Paare einmal
ids = list(entries.keys())
with open(args.pairs, 'w') as f:
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            f.write(f"{ids[i]} {ids[j]}\n")

print(f"Seqlib: {args.seqlib} ({len(entries)} Einträge)")
print(f"Pairs:  {args.pairs} ({len(ids)*(len(ids)-1)//2} Paare)")
