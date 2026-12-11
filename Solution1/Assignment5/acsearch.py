#!/usr/bin/python3

import urllib.request
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--ac", required = True)
args = parser.parse_args()
query  = args.ac

def swissprot_search(query):


    url = "https://rest.uniprot.org/uniprotkb/" + query + ".fasta"
    try:
        with urllib.request.urlopen(url) as response:
            fasta = response.read().decode('utf-8')
        print(fasta)

    #Server erreicht aber antwortet mit einem Fehlercode
    except urllib.error.HTTPError as e:
        print("HTTP Error:", e.code)    

    #Verbindung zum Server oder URL klappt grundsätzlich nicht 
    except urllib.error.URLError as e:
        print("URL Error:", e.reason)


swissprot_search(query)    