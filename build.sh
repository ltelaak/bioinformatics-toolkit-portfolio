#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
OUTPUT="$ROOT/Solution3/finaljars"
LIB="$OUTPUT/lib"

PICOCLI_VERSION="4.7.6"
PICOCLI="$LIB/picocli-$PICOCLI_VERSION.jar"

mkdir -p "$OUTPUT" "$LIB"

BUILD_DIR="$(mktemp -d)"
trap 'rm -rf "$BUILD_DIR"' EXIT

# Download dependency
if [ ! -f "$PICOCLI" ]; then
    echo "Downloading picocli..."
    curl -fL --retry 2 \
        "https://repo.maven.apache.org/maven2/info/picocli/picocli/$PICOCLI_VERSION/picocli-$PICOCLI_VERSION.jar" \
        -o "$PICOCLI"
fi

# Collect Java source files
sources=()

while IFS= read -r -d '' file; do
    sources+=("$file")
done < <(
    find "$ROOT/Solution3/Alignment/src" \
         "$ROOT/Solution3/GOR/src" \
         -name "*.java" -print0
)

# Compile Java sources
echo "Compiling Java source files..."
mkdir -p "$BUILD_DIR/classes"

javac --release 21 -encoding UTF-8 \
    -cp "$PICOCLI" \
    -d "$BUILD_DIR/classes" \
    "${sources[@]}"

# Package executable JAR files
build_jar() {
    local name="$1"
    local main_class="$2"

    printf 'Manifest-Version: 1.0\nMain-Class: %s\nClass-Path: lib/picocli-%s.jar\n\n' \
        "$main_class" "$PICOCLI_VERSION" \
        > "$BUILD_DIR/manifest.mf"

    jar --create \
        --file "$OUTPUT/$name.jar" \
        --manifest "$BUILD_DIR/manifest.mf" \
        -C "$BUILD_DIR/classes" .

    echo "Created: $name.jar"
}

build_jar alignment ali.ParserAndRunner
build_jar validateAli vali.ValidationMain
build_jar train train.TrainMain
build_jar predict predict.PredictRunner
build_jar validateGor validation.Validator

echo "Build completed successfully."
