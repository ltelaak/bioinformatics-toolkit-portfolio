#!/usr/bin/python3
import argparse
import os
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument('--inputdir', required=True)
args = parser.parse_args()
database = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"),user=os.environ["DB_USER"], database=os.environ["DB_NAME"], password=os.environ["DB_PASSWORD"])
cursor = database.cursor(buffered=True)

def parse_ali(file_obj):
    entries = []
    current = {}
    family = ""
    in_sequence = False
    sequence_lines = []
    for line in file_obj:
        if line.startswith("C; family:"):
            family = line.strip().split("C; family:")[1].strip()
        elif line.startswith(">P1;"):
            if current:
                current["sequence"] = "".join(sequence_lines).replace("*", "")
                entries.append(current)
            current = {"family": family,}
            sequence_lines = []
            in_sequence = False
            pdb_id = line.strip().split(">P1;")[1]
            current["pdb_id"] = pdb_id
        elif line.startswith("structure"):
            organism = line.strip().split(":")[7].strip()
            current["organism"] = organism
            in_sequence = True
        elif in_sequence and line and not line.startswith("C;"):
            sequence_lines.append(line.strip())
    if current:
        current["sequence"] = "".join(sequence_lines).replace("*", "")
        entries.append(current)        
    return entries 
         

def parse_tem(file_obj):
    entries = []
    current_id = None
    in_sequence = False
    sequence_lines = []
    for line in file_obj:
        if line.startswith(">P1;"):
            if in_sequence and sequence_lines:
                entries.append({"pdb_id": current_id, "ss_sequence": "".join(sequence_lines).replace("*", "")})
            current_id = line.strip().split(">P1;")[1]
            in_sequence = False
            sequence_lines = []
        elif line.strip().startswith("secondary structure and phi angle"):
            in_sequence = True
        elif in_sequence and line:
            sequence_lines.append(line.strip())
        else:
            in_sequence = False
    if in_sequence and sequence_lines:
        entries.append({"pdb_id": current_id, "ss_sequence": "".join(sequence_lines).replace("*", "")})
    return entries

counter = 0
for family_name in sorted(os.listdir(args.inputdir)):
    family_dir = os.path.join(args.inputdir, family_name)
    if not os.path.isdir(family_dir):
        continue
    ali_file = None
    tem_file = None
    for file_name in os.listdir(family_dir):
        if file_name.lower() == family_name.lower() + ".ali":
            ali_file = os.path.join(family_dir, file_name)
        elif file_name.lower() == family_name.lower() + ".tem":
            tem_file = os.path.join(family_dir, file_name)
    if not os.path.isfile(ali_file) or not os.path.isfile(tem_file):
        print(f"Missing .ali or .tem file for family {family_name}, skipping.")
        continue
    
    with open(ali_file, "r") as f:
        ali_entries = parse_ali(f)
    with open(tem_file, "r") as f:
        tem_entries = parse_tem(f) 
    
    combined_entries = {}
    for ali_entry in ali_entries:
        combined_entries[ali_entry["pdb_id"]] = {"family": ali_entry["family"], "organism": ali_entry["organism"], "ali_sequence": ali_entry["sequence"]}
    for tem_entry in tem_entries:
        if tem_entry["pdb_id"] in combined_entries:
            combined_entries[tem_entry["pdb_id"]]["ss_sequence"] = tem_entry["ss_sequence"]

    for pdb_id, entry in combined_entries.items():
        pdb_id_raw = pdb_id[:4]
        chain = pdb_id[4:] if len(pdb_id) > 4 else "" 
        if entry["organism"]:
            cursor.execute("INSERT IGNORE INTO Organismus (name) VALUES (%s)", (entry["organism"],))
        
        cursor.execute("SELECT quelle_id FROM Sequenz WHERE quelle_db = 'homstrad' AND quelle_id = %s", (pdb_id,))
        result = cursor.fetchone()
        if result:
            seq_id = result[0]
            print(f"{pdb_id} already in Sequenz, skipping")
            
        else:
            cursor.execute("INSERT INTO Sequenz (sequenz, art, quelle_db, quelle_id, organismus) VALUES (%s, %s, %s, %s, %s)", (entry["ali_sequence"].replace("-", ""), "Protein", "homstrad", pdb_id, ali_entry.get("organism", None)))
            seq_id = cursor.lastrowid
        cursor.execute("INSERT IGNORE INTO Protein (id) VALUES (%s)", (seq_id,))
        cursor.execute("INSERT IGNORE INTO Alignment (pdb_id, pdb_chain, family, aligned_sequence, sequence_id) VALUES (%s, %s, %s, %s, %s)", (pdb_id_raw, chain, entry["family"], entry["ali_sequence"], seq_id))
        cursor.execute("INSERT IGNORE INTO SecondaryStructure (pdb_id, pdb_chain, secondary_structure_sequence, family, sequence_id) VALUES (%s, %s, %s, %s, %s)", (pdb_id_raw, chain, entry["ss_sequence"], entry["family"], seq_id))
        print(f"{pdb_id} added")
    database.commit()
    # counter += 1
    # if counter >5:
    #     break    