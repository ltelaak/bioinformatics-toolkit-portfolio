#!usr/bin/python3
import os
import subprocess
from collections import defaultdict

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


ALI_JAR = f"{PROJECT_ROOT}/Solution3/finaljars/alignment.jar"
VAL_JAR = f"{PROJECT_ROOT}/Solution3/finaljars/validateAli.jar"
TESTSETS = f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/datasets/testsets_3_max_per_family"
MATRIX_DIR = f"{PROJECT_ROOT}/Solution3/Alignment/Data/MATRICES"
OUTPUT = f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/results/cap_per_family_3/results_cap_family_3.tsv"

MATRICES = ["dayhoff.mat", "blosum62.mat", "pam250.mat", "BlakeCohenMatrix.mat"]
ALGORITHMS = [("NW", True), ("Gotoh", False)]

OUTPUT_BONUS      = f"{PROJECT_ROOT}/Solution3/Alignment/src/vali/results/plots/hyperparameter_test_max_3_family/results_bonus_gap_params.tsv"
BONUS_MATRIX      = "dayhoff.mat"
NW_GAP_VALUES     = [-1, -2, -4, -6, -8, -10, -12]
GOTOH_GAP_OPENS   = [-2, -4, -6, -8, -10, -12]
GOTOH_GAP_EXTENDS = [-1, -2, -4, -6, -8] 


def load_meta(testset_dir):
    meta = {}

    path = os.path.join(testset_dir, "ids_and_sequences.txt")
    with open(path) as f:
        lines = f.readlines()
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith(">"):
            parts = line[1:].split()
            id1 = parts[0]
            id2 = parts[1]
            identity = float(parts[2])
            bin_label = parts[3]
            key = (id1, id2)
            meta[key] = (identity, bin_label)
            i += 3
        else:
            i += 1
    return meta

def run_aligner(testset_dir, matrix_path, use_nw, gap_open=None, gap_extend = None, gap_linear = None):
    testset_path = os.path.join(testset_dir, "ids_and_sequences.txt")
    
    cmd = ["java", "-jar", ALI_JAR, "--input", testset_path, "-m", matrix_path, "--mode", "global", "--format", "ali", "--validation"]
    if use_nw:
        cmd.append("--nw")
        if gap_linear is not None:
            cmd += ["--ge", str(gap_linear)]
    else: 
        if gap_open is not None:
            cmd += ["--go", str(gap_open)]
        if gap_extend is not None:
            cmd += ["--ge", str(gap_extend)]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        print(f"[ERROR] Aligner failed! returncode={result.returncode}")
        print(f"[ERROR] stderr: {result.stderr[:500]}")
    return result.stdout

def run_validation(vali_input):
    vali_input = vali_input.replace(",", ".")
    
    tmp_input = "/tmp/vali_input_tmp.txt"
    with open(tmp_input, "w") as f:
        f.write(vali_input)
    
    cmd = ["java", "-jar", VAL_JAR, "-f", tmp_input]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        print(f"[ERROR] Validator failed! returncode={result.returncode}")
        print(f"[ERROR] stderr: {result.stderr[:500]}")

    scores = {}
    lines = result.stdout.strip().split("\n")
    i = 0
    while i < len(lines):
        if lines[i].startswith(">"):
            parts = lines[i][1:].split()
            id_pair = parts[0]
            sensitivity = float(parts[2].replace(",", "."))
            specificity = float(parts[3].replace(",", "."))
            coverage = float(parts[4].replace(",", "."))
            mse = float(parts[5].replace(",", "."))
            inverse_mse = float(parts[6].replace(",", "."))
            scores[id_pair] = (sensitivity, specificity, coverage, mse, inverse_mse)
            i += 5
        else:
            i += 1
    return scores

def create_empty_bin():
    return {"sensitivity": [], "specificity": [], "coverage": [], "mse": [], "inverse_mse": [], "f1": []}

def write_result(scores, meta, matrix_name, algorithm, output_path, gap_open = "NA", gap_extend = "NA"):
    bin_data = defaultdict(create_empty_bin)

    for id_pair, (sensitivity, specificity, coverage, mse, inverse_mse) in scores.items():
        parts = id_pair.split("_")
        id1 = parts[0]
        id2 = parts[1]

        if (id1, id2) in meta:
            identity, bin_label = meta[(id1, id2)]
        elif (id2, id1) in meta:
            identity, bin_label = meta[(id2, id1)]
        else:
            continue
       
        bin_data[bin_label]["sensitivity"].append(sensitivity)
        bin_data[bin_label]["specificity"].append(specificity)
        bin_data[bin_label]["coverage"].append(coverage)
        bin_data[bin_label]["mse"].append(mse)
        bin_data[bin_label]["inverse_mse"].append(inverse_mse)
        f1 = (2 * specificity * sensitivity / (specificity + sensitivity) if (specificity + sensitivity) > 0 else 0.0)
        bin_data[bin_label]["f1"].append(f1)

    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "a") as f:
        for bin_label in sorted(bin_data.keys()):
            d = bin_data[bin_label]
            n = len(d["sensitivity"])
            if n == 0:
                continue
            f.write("\t".join([matrix_name, algorithm,str(gap_open), str(gap_extend), bin_label, str(n), f"{sum(d['sensitivity'])/n:.4f}", f"{sum(d['specificity'])/n:.4f}", f"{sum(d['coverage'])/n:.4f}", f"{sum(d['mse'])/n:.4f}", f"{sum(d['inverse_mse'])/n:.4f}", f"{sum(d['f1'])/n:.4f}"]) + "\n")


meta = load_meta(TESTSETS)

def run_one_test(meta):
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w") as f:
        f.write("matrix\talgorithm\tgap_open\tgap_extend\tbin\tpairs\tmean_sensitivity\tmean_specificity\tmean_coverage\tmean_mse\tmean_inverse_mse\tf1\n")

    for matrix_file in MATRICES:
        matrix_path = os.path.join(MATRIX_DIR, matrix_file)
        matrix_name = matrix_file.replace(".mat", "")
        
        for algo_name, use_nw in ALGORITHMS:
            alignments = run_aligner(TESTSETS, matrix_path, use_nw, gap_linear=-6)
            scores     = run_validation(alignments)
            write_result(scores, meta, matrix_name, algo_name, OUTPUT)
        
def run_bonus(meta):
    os.makedirs(os.path.dirname(OUTPUT_BONUS), exist_ok=True)
    with open(OUTPUT_BONUS, "w") as f:
        f.write("matrix\talgorithm\tgap_open\tgap_extend\tbin\tpairs\tmean_sensitivity\tmean_specificity\tmean_coverage\tmean_mse\tmean_inverse_mse\tf1\n")

    matrix_path = os.path.join(MATRIX_DIR, BONUS_MATRIX)
    for gap_val in NW_GAP_VALUES:
        print(f"Bonus NW – gap={gap_val} ...")
        alignments = run_aligner(TESTSETS, matrix_path, use_nw=True,
                                 gap_linear=gap_val)
        scores     = run_validation(alignments)
        write_result(scores, meta, "dayhoff", "NW", OUTPUT_BONUS,
                     gap_open=gap_val, gap_extend="NA")
    for go in GOTOH_GAP_OPENS:
        for ge in GOTOH_GAP_EXTENDS:
            print(f"Bonus Gotoh – gap_open={go}, gap_extend={ge} ...")
            alignments = run_aligner(TESTSETS, matrix_path, use_nw=False,
                                     gap_open=go, gap_extend=ge)
            scores     = run_validation(alignments)
            write_result(scores, meta, "dayhoff", "Gotoh", OUTPUT_BONUS,
                         gap_open=go, gap_extend=ge)


run_one_test(meta)


