import os
import argparse
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument("--pdb1", required = True)
parser.add_argument("--pdb2" , required = False)
args = parser.parse_args()

pdb1 = args.pdb1
pdb2 = args.pdb2

chain1 = pdb1[4:]
pdb1 = pdb1[:4]

if pdb2 is not None:
    chain2 = pdb2[4:]
    pdb2 = pdb2[:4]
else:
    pdb2 = None
    chain2 = None    


db = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"])
cursor = db.cursor() 

def find_families_for_pdb(pdb, chain):
    sql = """
        SELECT DISTINCT family
        FROM Alignment
        WHERE pdb_id = %s AND pdb_chain = %s
        ORDER BY family
    """
    cursor.execute(sql, (pdb, chain ))
    return [row[0] for row in cursor.fetchall()]


def find_common_families(pdb1, chain1, pdb2, chain2):
    sql = """
        SELECT family
        FROM Alignment
        WHERE (pdb_id = %s AND pdb_chain = %s)
            OR(pdb_id = %s AND pdb_chain = %s)
        GROUP BY family
        HAVING COUNT(*) = 2
        ORDER BY family
    """
    cursor.execute(sql, (pdb1, chain1, pdb2, chain2))
    return [row[0] for row in cursor.fetchall()]


def get_family_alignment(family_id):
    sql = """
        SELECT pdb_id, pdb_chain, aligned_sequence
        FROM Alignment
        WHERE family = %s
        ORDER BY pdb_id, pdb_chain
    """
    cursor.execute(sql, (family_id,))
    return cursor.fetchall()

def get_secondary_structure(family_id, pdb, pdb_chain):
    sql = """
            SELECT secondary_structure_sequence
            FROM SecondaryStructure
            WHERE family = %s AND pdb_id = %s AND pdb_chain = %s
        """
    cursor.execute(sql, (family_id, pdb, pdb_chain ))

    row = cursor.fetchone()
    return row[0] if row else None

def extract_pairwise(msa, pdb1, chain1, pdb2, chain2):
    s1 = None
    s2 = None
    for pid, ch, ali in msa:
        if pid == pdb1 and ch == chain1:
            s1 = ali
        if pid == pdb2 and ch == chain2:
            s2 = ali 

    return s1,s2           


if pdb2 is None:
    families = find_families_for_pdb(pdb1, chain1)

    for fam in families:
        msa = get_family_alignment(fam)
        ss = get_secondary_structure(fam, pdb1, chain1)
        print("FAMILY:", fam)
        print("SS:", ss if ss else "N/A" )
        for pid, ch, ali in msa:
            print(f">{pid}_{ch}")
            print(ali)
        print()    

    if not families:
        print("No families found")
else:
    
    common = find_common_families(pdb1, chain1, pdb2, chain2)

    if common:
        for fam in common:
            msa = get_family_alignment(fam)
            a1, a2 = extract_pairwise(msa, pdb1, chain1, pdb2, chain2)
    
        print("COMMON FAMILY:", fam)
        print(f"PDB1: {pdb1}_{chain1}")
        print(a1 if a1 else "N/A")
        print(f"PDB2: {pdb2}_{chain2}")
        print(a2 if a2 else "N/A")
        print()
    
    else:
        print("NO COMMON FAMILIES FOUND\n")

        print("Families for PDB1 ")
        families1 = find_families_for_pdb(pdb1, chain1)
        for fam in families1:
            msa = get_family_alignment(fam)
            print("FAMILY:", fam)
            for pid, ch, ali in msa:
                print(f">{pid}_{ch}")
                print(ali)
            print()

        if not families1:
            print("No families found")    

        print("Families for PDB2 ")
        families2 = find_families_for_pdb(pdb2, chain2)
        for fam in families2:
            msa = get_family_alignment(fam)
            print("FAMILY:", fam)
            for pid, ch, ali in msa:
                print(f">{pid}_{ch}")
                print(ali)
            print()

        if not families2:
            print("No families found")        
    