# Bioinformatics Toolkit

### Protein Secondary Structure Prediction & Scientific Software Development

Java · Python · SQL · HTML · CSS · JavaScript · JSmol

A collection of bioinformatics algorithms, scientific analysis
tools and web-based applications developed during a collaborative
programming practical in the B.Sc. Bioinformatics program at
LMU Munich and the Technical University of Munich (TUM).

The main focus of my contribution was the implementation,
evaluation and web integration of protein secondary structure
prediction algorithms based on the GOR method.

## My Contributions

### Protein Structure Prediction

- Co-developed the GOR I, III and IV training and prediction
  algorithms in Java.
- Implemented GOR V for multiple sequence alignment-based
  secondary structure prediction.
- Implemented Q3 accuracy and Segment Overlap (SOV)
  evaluation metrics, including structure-specific scores.
- Contributed to the integration of prediction and evaluation
  functionality into the web application.
- Implemented interactive 3D protein visualization using JSmol,
  highlighting incorrectly predicted structural positions.

### Python and Database Development

- PROSITE protein pattern scanning.
- Sequence pattern incidence analysis.
- CRISPR sequence extraction and filtering.
- SQL-based protein pattern scanning.
- Retrieval of protein structures from the Protein Data Bank.
- Automated molecular visualization using Jmol.
- Contributions to database design and process monitoring.

### Software Engineering

For this portfolio version, I added a reproducible Java build
system, automated GOR smoke tests, dependency documentation
and environment-based database configuration.

## Protein Secondary Structure Prediction

The GOR method uses statistical information derived from protein
sequences with known secondary structures to predict structural
classes at individual amino acid positions.

The implementation supports three structural classes:

- **H:** Alpha helix
- **E:** Beta strand
- **C:** Coil

| Method | Approach |
| --- | --- |
| GOR I | Position-specific amino acid statistics |
| GOR III | Central residue-dependent statistics |
| GOR IV | Pairwise residue information within a sliding window |
| GOR V | Aggregation of predictions across homologous aligned sequences |

GOR I, III and IV support model training and single-sequence
prediction. GOR V extends these models by incorporating
evolutionary information from multiple sequence alignments.

Pretrained models based on the CB513 and Hobohm97 datasets
are included in the repository.

## Web Application

The original web application integrates scientific algorithms
with an interactive browser-based interface using HTML, CSS,
JavaScript and a Python CGI backend.

### Prediction Interface

The interface provides options for:

- Protein identifiers from PDB and UniProt
- FASTA sequence input and file uploads
- Multiple sequence alignment uploads
- Pretrained model selection
- Custom training data and model uploads
- Prediction confidence visualization
- Post-processing and validation

![GOR prediction interface](docs/images/Gor%20interface.png)

### Prediction and Validation

The evaluation interface displays predicted and observed
secondary structures, residue-level discrepancies,
structure confidence values and evaluation metrics.

Results can be sorted by Q3 and SOV and exported for
further analysis.

![Detailed GOR validation](docs/images/gor_run_detailed.png)

### Interactive 3D Protein Visualization

An interactive JSmol viewer connects sequence-level prediction
errors with their spatial positions in an experimentally
determined protein structure.

Incorrectly predicted structural positions are highlighted
in blue, supporting visual inspection of prediction errors.

![Interactive protein visualization](docs/images/gor_visualized.png)

### Evaluation Dashboard

The web application also provides graphical summaries
of overall and structure-specific evaluation metrics.

![GOR evaluation dashboard](docs/images/gor_run_summary.png)

The screenshots show an example validation of protein 1TIM,
chain A. They illustrate the application workflow rather
than aggregate model performance.

## Evaluation Results

The following mean scores are taken from the original
project's stored test-set evaluation reports for a
sliding window size of 17.

| Method | Mean Q3 | Mean SOV |
| --- | ---: | ---: |
| GOR I | 60.5% | 56.5% |
| GOR III | 61.3% | 52.8% |
| GOR IV | 47.1% | 37.2% |

Q3 measures residue-level classification accuracy, while SOV
evaluates the agreement between secondary structure segments.

The original evaluation files are available in
[the test-set results directory](Solution3/GOR/datasets/test_set/results/17/).

These results are retained from the collaborative project.
They have not been independently reproduced for this portfolio
release.

## Additional Bioinformatics Tools

The collaborative toolkit also includes:

- Global, local and free-shift sequence alignment
- Needleman-Wunsch and Gotoh alignment algorithms
- Alignment benchmarking and validation
- Genome and open reading frame analysis
- DNA, RNA and protein sequence processing
- PROSITE pattern recognition
- CRISPR sequence analysis
- Protein contact maps
- MySQL-backed biological data retrieval

![Toolkit navigation](docs/images/web_navigation.png)

## Repository Structure

    bioinformatics-toolkit/
    ├── Solution1/          # Python bioinformatics tools
    ├── Solution2/          # Databases and structural bioinformatics
    ├── Solution3/
    │   ├── Alignment/      # Sequence alignment
    │   ├── GOR/            # Training, prediction and evaluation
    │   └── GOR_HTML/       # Web application
    ├── docs/images/        # Application screenshots
    ├── build.sh            # Java build automation
    ├── smoke_test.sh       # Automated GOR functionality tests
    ├── requirements.txt    # Python dependencies
    └── .env.example        # Database configuration template

## Getting Started

### Requirements

- JDK 21 or newer
- Bash and curl
- Internet access for the initial Java dependency download
- Python 3.12 recommended for legacy Python and CGI scripts

The Java build and GOR smoke tests were verified locally
on macOS using JDK 25.

### Build Java Applications

```bash
bash build.sh
```

The build script downloads picocli and compiles the Java
source code into five executable JAR files:

- alignment.jar
- validateAli.jar
- train.jar
- predict.jar
- validateGor.jar

The compiled applications are stored in Solution3/finaljars/.

### Run Automated Smoke Tests

```bash
bash smoke_test.sh
```

The smoke tests cover:

- GOR I, III and IV model training
- Single-sequence secondary structure prediction
- GOR V multiple sequence prediction
- Q3 and SOV validation
- Basic prediction output consistency

The GOR smoke tests have passed locally.
They verify technical functionality rather than full
scientific correctness or benchmark reproducibility.

### Example: Predict Secondary Structure

Create an example FASTA file:

```bash
printf '>example\nMVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTK\n' > /tmp/example.fasta
```

Run prediction using a pretrained GOR III model:

```bash
java -jar Solution3/finaljars/predict.jar \
  --model Solution3/GOR/datasets/cb513/model_files/gor3_cb513_model.txt \
  --seq /tmp/example.fasta \
  --format txt
```

The output contains the amino acid sequence (AS) and its
predicted secondary structure (PS).

### Example: Train a GOR Model

```bash
java -jar Solution3/finaljars/train.jar \
  --db Solution3/GOR/datasets/cb513/CB513DSSP.db \
  --method gor3 \
  --model /tmp/gor3_model.txt
```

### Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For scripts requiring MySQL access, copy the configuration
template and provide your own database credentials:

```bash
cp .env.example .env
```

Some scripts additionally require external scientific tools,
datasets or a configured database.

## Authors and Contributions

This project was developed collaboratively by:

- [Luis Telaak](https://github.com/ltelaak)
- [Neo Mehmedinovic](https://github.com/Neo-Meh)
- [David H. Nar](https://github.com/davidav4000)
- [Daniel Poock](https://github.com/poockdaniel)

The original toolkit is a shared team achievement.
My individual contributions are described in the
"My Contributions" section above.

This repository represents a portfolio-oriented
version of the original academic project.

## Project Context and Limitations

This repository originates from a collaborative university
programming practical. The complete toolkit includes work
from multiple contributors; my individual contributions are
described separately above.

The original web application was developed for the university
server infrastructure. It depends on legacy CGI components,
including the university-specific mycgi module.

The screenshots document the original application. A
standalone public web deployment is not provided.

The Java GOR command-line workflow is supported by the
included build and smoke-test scripts. The remaining
historical tools and server-dependent workflows have not
been comprehensively retested.

