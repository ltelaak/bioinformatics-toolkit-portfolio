
#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

JARS="Solution3/finaljars"
DATA="Solution3/GOR/datasets"
TMP="$(mktemp -d)"

trap 'rm -rf "$TMP"' EXIT

cat > "$TMP/test.fasta" <<'EOF'
>test_protein
MVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTK
EOF

check_prediction() {
    awk '
        /^AS / { sequence = $2 }
        /^PS / { prediction = $2 }
        END {
            if (length(sequence) == 0 ||
                length(sequence) != length(prediction) ||
                prediction !~ /^[HEC-]+$/ ||
                prediction !~ /[HEC]/)
                exit 1
        }
    ' "$1"
}

# Training and single-sequence prediction
for method in gor1 gor3 gor4; do
    echo "Testing $method training..."

    java -jar "$JARS/train.jar" \
        --db "$DATA/cb513/CB513DSSP.db" \
        --method "$method" \
        --model "$TMP/${method}_model.txt"

    test -s "$TMP/${method}_model.txt"

    echo "Testing $method prediction..."

    java -jar "$JARS/predict.jar" \
        --model "$TMP/${method}_model.txt" \
        --seq "$TMP/test.fasta" \
        --format txt > "$TMP/${method}.prd"

    check_prediction "$TMP/${method}.prd"

    echo "$method passed."
done

# Multiple-sequence prediction
echo "Testing GOR V..."

mkdir -p "$TMP/alignments"

cp "$DATA/CB513MultipleAlignments/154l.aln" \
    "$TMP/alignments/"

java -jar "$JARS/predict.jar" \
    --model "$DATA/cb513/model_files/gor1_cb513_model.txt" \
    --maf "$TMP/alignments" \
    --format txt > "$TMP/gor5.prd"

check_prediction "$TMP/gor5.prd"

echo "GOR V passed."

# Prediction validation
echo "Testing Q3 and SOV validation..."

head -n 3 "$TMP/alignments/154l.aln" \
    > "$TMP/reference.seclib"

java -jar "$JARS/validateGor.jar" \
    -p "$TMP/gor5.prd" \
    -r "$TMP/reference.seclib" \
    -s "$TMP/summary.txt" \
    -d "$TMP/detailed.txt" \
    -f txt

test -s "$TMP/summary.txt"
test -s "$TMP/detailed.txt"

grep -Eq '^Q3[[:space:]]+[0-9]' "$TMP/summary.txt"
grep -Eq '^SOV[[:space:]]+[0-9]' "$TMP/summary.txt"

echo "Validation passed."
echo "All GOR smoke tests passed."
