#!/usr/bin/python3

import os
from argparse import ArgumentParser
import argparse
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = ArgumentParser()

parser.add_argument('--keyword', dest='keyword_list', help='Keywords to look for', nargs='+')
group = parser.add_mutually_exclusive_group(required=True)
group.add_argument('--swissprot', dest='sp_file', type=argparse.FileType('r'))
group.add_argument('--db', dest='db', action='store_true')

args = parser.parse_args()

kw_list = args.keyword_list
sp_file = args.sp_file
db = args.db

def spkeyword(input_file):
    ac_list = list() # Liste aller AC's, die gegebenen Keywords beinhalten
    curr_acs = [] # Accession Nummer(n) des momentanen Eintrags
    with input_file:
        for line in input_file:
            # Anfang des Eintrags --> AC Nummern merken
            if line.startswith('AC'):
                curr_ac_line = line.rstrip().split('   ')[1].rstrip(';.').split('; ') # Kreieren der Liste von AC Nummern des momentanen Eintrags
                curr_acs.extend(curr_ac_line)
            # KW Felder des momentanen Eintrags und wenn KW Felder eines der kw in kw_list enthalten --> Prüfen und AC Nummern zu ac_list hinzufügen
            elif line.startswith('KW') and check_keywords_in_line(kw_list, line):
                ac_list.extend(curr_acs)
            # Ende des Eintrags --> AC Nummer des momentanen Eintrags verwerfen
            elif line.startswith('//'):
                curr_acs = []
    out_list = list(set(ac_list)) # Entfernen von Duplikaten
    print_results(out_list)

def spkeyword_db():
    db = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"], port=int(os.getenv("DB_PORT", "3307")))
    cursor = db.cursor()
    param_placeholders = ', '.join('%s' for kw in kw_list)
    query = f'SELECT DISTINCT quelle_id FROM Sequenz JOIN Keywords ON Sequenz.id = Keywords.id WHERE keyword IN ({param_placeholders})'
    cursor.execute(query, kw_list)
    out_list = [ac[0] for ac in cursor.fetchall()]
    print_results(out_list)
    db.close()

def check_keywords_in_line(kw_list, line):
    kw_line_set = set(line.rstrip().split('   ')[1].rstrip(';.').split('; ')) # Überführen der Zeile in überprüfbare Liste
    # Wenn ein kw in kw_list in der kw_line_list enthalten --> True --> AC Nummer des Eintrags mit dieser KW Zeile wird zu ac_list hinzugefügt 
    return bool(set(kw_list) & kw_line_set)

def print_results(ac_list):
    for ac in sorted(ac_list):
        print(ac)

if sp_file:
    spkeyword(sp_file)
else:
    spkeyword_db()