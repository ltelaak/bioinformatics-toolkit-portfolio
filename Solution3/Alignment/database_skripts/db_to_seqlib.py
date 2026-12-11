import os
import argparse
import sys
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()

group = parser.add_mutually_exclusive_group(required=True)
group.add_argument('--ac',       dest='ac_list',  nargs='+',
                   help='SwissProt AC-Nummern → Sequenz aus DB holen')
group.add_argument('--pdb',      dest='pdb_list', nargs='+',
                   help='PDB-IDs (4- oder 5-stellig) → Sequenz aus DB holen')
group.add_argument('--homstrad', dest='hom_list', nargs='+',
                   help='PDB-IDs auf gemeinsame HOMSTRAD-Familie prüfen + Referenz schreiben')

parser.add_argument('--seqlib', required=True, help='Ausgabe-Seqlib für alignment.jar (id:sequence)')
parser.add_argument('--pairs',  required=True, help='Ausgabe-Pairs für alignment.jar (id1 id2)')
parser.add_argument('--ref',    default=None,  help='(nur --homstrad) Referenz-Datei für validateAli.jar')

args = parser.parse_args()


db = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3307")), user=os.environ["DB_USER"], database=os.environ["DB_NAME"], password=os.environ["DB_PASSWORD"])

cursor = db.cursor()

# ── Hilfsfunktionen ────────────────────────────────────────────────────────────

def write_seqlib_and_pairs(entries, seqlib_path, pairs_path):
    with open(seqlib_path, 'w') as f:
        for entry_id, seq in entries.items():
            f.write(f"{entry_id}:{seq}\n")
    ids = list(entries.keys())
    with open(pairs_path, 'w') as f:
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                f.write(f"{ids[i]} {ids[j]}\n")
    print(f"Seqlib: {seqlib_path} ({len(entries)} Einträge)")
    print(f"Pairs:  {pairs_path} ({len(ids)*(len(ids)-1)//2} Paare)")


def find_common_families(pdb1, chain1, pdb2, chain2):
    sql = """
        SELECT family FROM Alignment
        WHERE (pdb_id = %s AND pdb_chain = %s)
           OR (pdb_id = %s AND pdb_chain = %s)
        GROUP BY family HAVING COUNT(*) = 2
        ORDER BY family
    """
    cursor.execute(sql, (pdb1, chain1, pdb2, chain2))
    return [row[0] for row in cursor.fetchall()]


def get_pairwise_alignment(family, pdb1, chain1, pdb2, chain2):
    sql = """
        SELECT pdb_id, pdb_chain, aligned_sequence FROM Alignment
        WHERE family = %s
          AND ((pdb_id = %s AND pdb_chain = %s)
            OR (pdb_id = %s AND pdb_chain = %s))
    """
    cursor.execute(sql, (family, pdb1, chain1, pdb2, chain2))
    s1, s2 = None, None
    for pid, ch, ali in cursor.fetchall():
        if pid == pdb1 and ch == chain1:
            s1 = ali
        if pid == pdb2 and ch == chain2:
            s2 = ali
    return s1, s2

# ── Modus: --ac ────────────────────────────────────────────────────────────────
# sp_db.py schreibt: quelle_db='swissprot', quelle_id=AC (z.B. 'P12345')

if args.ac_list:
    param_list = ', '.join('%s' for _ in args.ac_list)
    cursor.execute(
        f"SELECT quelle_id, sequenz FROM Sequenz WHERE quelle_db = 'swissprot' AND quelle_id IN ({param_list})",
        args.ac_list)
    entries = {row[0]: row[1] for row in cursor.fetchall()}

    for ac in args.ac_list:
        if ac not in entries:
            print(f"[WARN] AC {ac} nicht in DB gefunden", file=sys.stderr)

    if not entries:
        print("[ERROR] Keine Sequenzen gefunden.", file=sys.stderr)
        sys.exit(1)

    write_seqlib_and_pairs(entries, args.seqlib, args.pairs)

# ── Modus: --pdb ───────────────────────────────────────────────────────────────
# homstrad_to_db.py schreibt: quelle_db='homstrad', quelle_id=pdb_id+chain (z.B. '1abcA')
# kein .upper() — homstrad_to_db.py übernimmt ID direkt aus der .ali-Datei

elif args.pdb_list:
    entries = {}
    for raw_id in args.pdb_list:
        raw_id = raw_id.strip()
        pdb_id = raw_id[:4]
        chain  = raw_id[4:] if len(raw_id) > 4 else None

        if chain:
            # mit Chain: quelle_id exakt = pdb_id + chain (z.B. '1abcA')
            cursor.execute(
                "SELECT sequenz FROM Sequenz WHERE quelle_db = 'homstrad' AND quelle_id = %s",
                (f"{pdb_id}{chain}",))
            row = cursor.fetchone()
            if row:
                entries[f"{pdb_id}_{chain}"] = row[0]
            else:
                print(f"[WARN] {pdb_id}{chain} nicht in DB", file=sys.stderr)
        else:
            # ohne Chain: alle Chains dieser PDB-ID holen (quelle_id LIKE '1abc%')
            cursor.execute(
                "SELECT quelle_id, sequenz FROM Sequenz WHERE quelle_db = 'homstrad' AND quelle_id LIKE %s",
                (f"{pdb_id}%",))
            rows = cursor.fetchall()
            if rows:
                for qid, seq in rows:
                    entries[f"{qid[:4]}_{qid[4:]}"] = seq
            else:
                print(f"[WARN] {pdb_id} nicht in DB", file=sys.stderr)

    if not entries:
        print("[ERROR] Keine Sequenzen gefunden.", file=sys.stderr)
        sys.exit(1)

    write_seqlib_and_pairs(entries, args.seqlib, args.pairs)

# ── Modus: --homstrad ──────────────────────────────────────────────────────────
# Sequenzen holen + gemeinsame Familie suchen + Referenz-Datei für validateAli.jar bauen

elif args.hom_list:
    parsed = []
    for raw_id in args.hom_list:
        raw_id   = raw_id.strip()
        pdb_id   = raw_id[:4]
        chain    = raw_id[4:] if len(raw_id) > 4 else ''
        entry_id = f"{pdb_id}_{chain}" if chain else pdb_id
        parsed.append((entry_id, pdb_id, chain))

    entries = {}
    for entry_id, pdb_id, chain in parsed:
        cursor.execute(
            "SELECT sequenz FROM Sequenz WHERE quelle_db = 'homstrad' AND quelle_id = %s",
            (f"{pdb_id}{chain}",))
        row = cursor.fetchone()
        if row:
            entries[entry_id] = row[0]
        else:
            print(f"[WARN] {pdb_id}{chain} nicht in DB", file=sys.stderr)

    if not entries:
        print("[ERROR] Keine Sequenzen gefunden.", file=sys.stderr)
        sys.exit(1)

    write_seqlib_and_pairs(entries, args.seqlib, args.pairs)

    ref_blocks  = []
    found_pairs = []
    id_list     = [(eid, pid, ch) for eid, pid, ch in parsed if eid in entries]

    for i in range(len(id_list)):
        for j in range(i + 1, len(id_list)):
            eid1, pdb1, ch1 = id_list[i]
            eid2, pdb2, ch2 = id_list[j]

            families = find_common_families(pdb1, ch1, pdb2, ch2)
            if not families:
                print(f"[INFO] {eid1} und {eid2} teilen keine HOMSTRAD-Familie", file=sys.stderr)
                continue

            fam = families[0]
            ref1, ref2 = get_pairwise_alignment(fam, pdb1, ch1, pdb2, ch2)

            if not ref1 or not ref2:
                print(f"[WARN] Familie {fam}: Alignment leer für {eid1}/{eid2}", file=sys.stderr)
                continue

            fam_safe = fam.replace(' ', '_')
            print(f"[OK] {eid1} <-> {eid2}  Familie: {fam_safe}")
            found_pairs.append((eid1, eid2, ref1, ref2))

            # Format für alignment.jar --validation --input:
            # >id1 id2
            # id1: GAPPED_REF_SEQ1   ← alignment.jar strippt Gaps selbst und aligniert
            # id2: GAPPED_REF_SEQ2
            # alignment.jar gibt dann direkt das validateAli.jar Format aus
            block = '\n'.join([
                f">{eid1} {eid2}",
                f"{eid1}: {ref1}",
                f"{eid2}: {ref2}",
                ''
            ])
            ref_blocks.append(block)

    if not found_pairs:
        print("[WARN] Keine gemeinsamen HOMSTRAD-Familien gefunden.")
        print("       Seqlib/Pairs geschrieben — Alignment ohne Validierung möglich.")
    elif args.ref:
        with open(args.ref, 'w') as f:
            f.write('\n'.join(ref_blocks))
        print(f"Referenz: {args.ref} ({len(found_pairs)} Paare mit HOMSTRAD-Alignment)")
    else:
        print('\n'.join(ref_blocks))
