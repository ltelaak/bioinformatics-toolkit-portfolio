#!/usr/bin/python3
import argparse
import os
from itertools import combinations
from collections import Counter, defaultdict
import random    

parser = argparse.ArgumentParser()
parser.add_argument('--inputdir', required=True)
#parser.add_argument('--output', required=True)
args = parser.parse_args()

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

def remove_common_gaps(seq1, seq2):
    result1, result2 = "", ""
    for c1, c2 in zip(seq1, seq2):
        if c1 == '-' and c2 == '-':
            continue
        result1 += c1
        result2 += c2
    return result1, result2

def sequence_identity(seq1, seq2):
    matches = sum(c1 == c2 for c1, c2 in zip(seq1, seq2) if c1 != '-' and c2 != '-')
    aligned = sum(1 for c1, c2 in zip(seq1, seq2) if c1 != '-' and c2 != '-')
    return matches / aligned if aligned > 0 else 0



bins = defaultdict(list)
#size_counter = Counter()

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


    for e1, e2 in combinations(ali_entries, 2):
        seq1, seq2 = remove_common_gaps(e1['sequence'], e2['sequence'])
        identity = sequence_identity(seq1, seq2)
        bucket = min(int(identity * 10) * 10, 90)
        bins[bucket].append({"id1": e1['pdb_id'], "id2": e2['pdb_id'], "family": family_name, "seq1_raw": seq1.replace("-", ""), "seq2_raw": seq2.replace("-", ""), "ref_ali1": seq1, "ref_ali2": seq2, "identity": identity})

MAX_PER_FAMILY = 3
random.seed(99)

selected = []

for bucket in sorted(bins.keys()):
    pool = bins[bucket]
    random.shuffle(pool)

    family_count = {}
    capped = []
    for pair in pool:
        fam = pair["family"]
        if fam not in family_count:
            family_count[fam] = 0
        if family_count[fam] < MAX_PER_FAMILY:
            capped.append(pair)
            family_count[fam] += 1

    chosen = capped
    selected.extend(chosen)

    n_families = len(set(p["family"] for p in chosen))
    print(f"{bucket}-{bucket+10}%: {len(chosen)} pairs aus {n_families} Familien")

print(f"\nGesamt: {len(selected)} pairs")

outdir = "progprakt-12/Solution3/Alignment/src/vali/datasets/testsets_3_max_per_family"
os.makedirs(outdir, exist_ok=True)

testset_file = open(os.path.join(outdir, "ids_and_sequences.txt"), "w")

for pair in selected:
    low = min(int(pair["identity"] * 10) * 10, 90)
    high = low + 10
    bin_label = f"{low}-{high}%"

    testset_file.write(f">{pair['id1']} {pair['id2']} {pair['identity']:.4f} {bin_label}\n")
    testset_file.write(f"{pair['id1']}: {pair['ref_ali1']}\n")
    testset_file.write(f"{pair['id2']}: {pair['ref_ali2']}\n")

testset_file.close()

print(f"Testset mit {len(selected)} Paaren erstellt in Verzeichnis: {outdir}")


#    size_counter[len(ali_entries)] += 1

# print("Anzahl Sequenzen\tAnzahl Familien")
# for size in sorted(size_counter):
#     print(f"{size}\t\t\t{size_counter[size]}")

# print(f"\nGesamt Familien: {sum(size_counter.values())}")
# print(f"Familien mit genau 2 Sequenzen: {size_counter[2]}")
# print(f"Familien mit mehr als 2 Sequenzen: {sum(v for k,v in size_counter.items() if k > 2)}")

    # if len(ali_entries) != 2:
    #     continue

    # e1, e2 = ali_entries[0], ali_entries[1]
    # with open(args.output, "a") as out:
    #     out.write(f">{e1['pdb_id']} {e2['pdb_id']}\n")
    #     out.write(f"{e1['pdb_id']}: {e1['sequence']}\n")
    #     out.write(f"{e2['pdb_id']}: {e2['sequence']}\n")


