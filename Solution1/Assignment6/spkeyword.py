#!/usr/bin/python3

from argparse import ArgumentParser
import argparse

parser = ArgumentParser()

parser.add_argument('--keyword', dest='keyword_list', help='Keywords to look for', nargs='+')
parser.add_argument('--swissprot', dest="sp_file",help='Swiss-prot file path', type=argparse.FileType('r'))
args = parser.parse_args()

kw_list = args.keyword_list
sp_file = args.sp_file

def spkeyword(input_file):
    with input_file:
        # Liste aller AC's, die gegebenen Keywords beinhalten
        ac_list = list()
        # Accession Nummer(n) des momentanen Eintrags
        curr_acs = []
        for line in input_file:
            # Anfang des Eintrags --> AC Nummern merken
            if line.startswith('AC'):
                curr_ac_line = line.rstrip().split('   ')[1].split('; ') # Kreieren der Liste von AC Nummern des momentanen Eintrags
                curr_ac_line[-1] = curr_ac_line[-1][:-1] # Weiteres Formatieren der Liste (bei letztem Eintrag wird Punkt entfernt)
                curr_acs.extend(curr_ac_line)
            # KW Felder des momentanen Eintrags --> Prüfen
            if line.startswith('KW'):
                # Wenn KW Felder eines der kw in kw_list enthalten, so wird ac_list um diesen Eintrag (AC Nummer) erweitert
                if check_keywords_in_line(kw_list, line):
                    ac_list.extend(curr_acs)
            # Ende des Eintrags --> AC Nummer des momentanen Eintrags verwerfen
            if line.startswith('//'):
                curr_acs = []
    out_list = sorted(list(set(ac_list))) # Entfernen von Duplikaten
    for ac in out_list:
        print(ac)
    return out_list

def check_keywords_in_line(kw_list, line):
    kw_line_list = line.rstrip().split('   ')[1].split('; ')
    kw_line_list[-1] = kw_line_list[-1][:-1] # Überführen der Zeile in überprüfbare Liste
    # Wenn ein kw in kw_list in der kw_line_list enthalten --> True --> AC Nummer des Eintrags mit dieser KW Zeile wird zu ac_list hinzugefügt 
    for kw in kw_list:
        if kw in kw_line_list:
            return True
    return False

spkeyword(sp_file)

