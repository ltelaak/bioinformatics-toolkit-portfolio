import argparse
import sys

import urllib.request

parser=argparse.ArgumentParser()
parser.add_argument('--id',required=True)
parser.add_argument('--output',type=argparse.FileType('w'))
parser.add_argument('--fasta',action='store_true')#--fasta sagt nur dass das format fasta sein soll
#action=store_true ist eine Flag. True wenn --fasta im aufruf ist...Wird in main dann mit if geprüft!!!

def download_pdb(id):
    url=f"https://files.rcsb.org/download/{id}.pdb"#lädt die pdb aus dem internet
    data=urllib.request.urlopen(url) # type: ignore
    return data.read().decode('utf-8')

def pdp_to_fasta(pdb,id):
    AA3TO1 = {
    'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C',
    'GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I',
    'LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P',
    'SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V'}
    ketten={}
    for line in pdb.splitlines():
        if line.startswith("SEQRES"):
            sp=line.split()
            kette=line[11]#an stelle 11 ist kette
            AAS=line[19:].split()#19 fangen 3 stellige AS an
            ketten.setdefault(kette,[]).extend(AAS)#hängt AAS an passene  Kette
    result = []
    for kette, AAS in ketten.items():
        seq="".join(AA3TO1.get(aa, "X") for aa in AAS)#dict was 3 zu 1 macht
        result.append(f">{id}_{kette}\n{seq}")#erzeugt fasta header mit seq
    return "\n".join(result)#im fasta format zurückgeben

def main():
    args=parser.parse_args()
    pdb=download_pdb(args.id)
    if args.fasta:#prüft ob ausgabe als fasta sein soll
        output=pdp_to_fasta(pdb,args.id)
    else:
        output=pdb
    args.output.write(output)#schreibt output

main()
        

    

#https://files.rcsb.org/download/4hhb.pdb