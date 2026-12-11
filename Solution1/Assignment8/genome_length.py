#!/usr/bin/python3
import argparse
import re
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("--organism", nargs="+", required=True)
args = parser.parse_args()

url = "ftp://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/prokaryotes.txt"

with urllib.request.urlopen(url) as genome_report:
    lines = genome_report.read().decode("utf-8").splitlines()

header = lines[0].lstrip("#").strip().split("\t")

for line in lines[1:]:
    entries = line.strip().split("\t")
    table = dict(zip(header, entries))
    
    if table.get("Status") != "Complete Genome":
        continue
    
    name = table.get("Organism/Name")
    size = table.get("Size (Mb)")

    for pattern in args.organism:
        if re.search(pattern, name):
            print(name + "\t" + size)
            break