#!/usr/bin/env python3
import argparse
import urllib.request
import subprocess
import tempfile
from dotenv import load_dotenv
load_dotenv()
import os
import math

parser= argparse.ArgumentParser()
parser.add_argument('--id', nargs='+', required=True)#mehrere ids möglch
parser.add_argument('--output', type=str)#optional
#parser.add_argument('--colorize', action='store_true')#wieder flag hier

def download_pdb(id):#aus get_pdb.py
    url=f"https://files.rcsb.org/download/{id}.pdb"#lädt die pdb aus dem internet
    data=urllib.request.urlopen(url) # type: ignore
    return data.read().decode('utf-8')

def visualize_png(pdb,output,colourized=True):#aus visualize.py
    pdb_file=tempfile.NamedTemporaryFile(mode='w',delete=False, suffix='.pdb')#erstellt temporäre pdb datei
    pdb_file.write(pdb)# schreibt pdb in die datei
    pdb_file.close()    #schließen zum lesen
    pdb_path=pdb_file.name      #pfad zur datei

    skript=f'load "{pdb_path}";'#lädt die pdb datei in jmol
    skript+=' cartoon only;'
    if colourized:
        skript+=' color structure;'#färbt sec structure
    skript+=f' write image png "{output}";'#speichert bild

    skript_file=tempfile.NamedTemporaryFile(mode='w',delete=False)#erstellt temp skript datei
    skript_file.write(skript)
    skript_file.close()
    skript_path=skript_file.name

    subprocess.run(['java','-jar',os.environ["JMOL_JAR"],'-n','-s',skript_path])#jmol als teilprozess extern, -n no gui,-s sagt dass das nächste argument ein script ist. script ist textdatei mit jmol befehlen

    os.remove(pdb_path) #Wichtig!!! löscht temp files
    os.remove(skript_path)

def dist_Ca_Cb(pdb):
    ca_res=[]
    cb_res=[]
    for line in pdb.splitlines():
        if line.startswith("ATOM"):
            atom=line[13:15]
            entry=(line[21], int(line[22:26]))#speichern von chain und resnum(schlüssel)
            if atom== 'CA':
                ca_res.append(entry)
            elif atom== 'CB':
                cb_res.append(entry)
    
    first_ca= min(ca_res)
    last_ca=max(ca_res)

    first_cb=min(cb_res)
    last_cb=max(cb_res) # seperate first und last werte wegen AS wie glycin, der kien CB hat, dadurch kann kein CB dist gebildet werden falls glycin letzte AS ist
            
    positions = {}
    for line in pdb.splitlines():
        if line.startswith("ATOM") and line[13:15] in ("CA", "CB"):
            chain = line[21]
            resnum = int(line[22:26])
            if (chain, resnum) == first_ca and line[13:15]=='CA':#prüft dirst_CA mit chain und resnum und sucht sich dann CA dieser AS
                positions['CA_first'] = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            elif(chain, resnum) == last_ca and line [13:15]=='CA':
                positions['CA_last'] = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            elif (chain, resnum) == first_cb and line[13:15]=='CB':
                positions['CB_first'] = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            elif (chain,resnum) == last_cb and line[13:15]=='CB':
                positions['CB_last'] = (float(line[30:38]), float(line[38:46]), float(line[46:54]))#FORM: CA_first : x,y,z, CB_first : x,y,z, CA_last : x,y,z, CB_last : x,y,z

    distance_ca1E_caL= math.sqrt(sum((positions['CA_first'][i] - positions['CA_last'][i])**2 for i in range(3)))#**2 weil wir wurzel^2 brauchen
    #Glycine hat kein CB deswegen prüfen ob CB vorhanden ist.Problem: selbst wenn Glycin kein CB hat , kann es in als min oder max gekennzeichnet werden, wegen CA
    distance_cbE_cbL = None
    if 'CB_first' in positions and 'CB_last' in positions:
      distance_cbE_cbL = math.sqrt(sum((positions['CB_first'][i] - positions['CB_last'][i])**2 for i in range(3)))
    

    return distance_ca1E_caL, distance_cbE_cbL


#ATOM   4363  N   HIS D 146       8.017  -8.391  28.269  1.00 11.76           N  
#also line[13:15] ist CB oder CA
#30:38 ist x, 38:46 ist y, 46:54 ist z

#ACHSENPARALLELE BOX: (minimale Box die das gesamte protein umgibt) achsenparallel:x=y=z
def bounding_box(pdb):
    min_x=min_y=min_z=float('inf')
    max_x=max_y=max_z=float('-inf')#negative werte
    for line in pdb.splitlines():
        if line.startswith("ATOM") :
            x=float(line[30:38])
            y=float(line[38:46])
            z=float(line[46:54])
            min_x=min(min_x,x)
            max_x=max(max_x,x)
            min_y=min(min_y,y)
            max_y=max(max_y,y)
            min_z=min(min_z,z)
            max_z=max(max_z,z)
    x_length=max_x-min_x #länge jeder seite der box
    y_length=max_y-min_y
    z_length=max_z-min_z
    volumen=x_length*y_length*z_length
    return x_length, y_length, z_length, volumen

#Anzahl AS in sekundärstrukturen
def Sek_Struk_fraction(pdb):   
    ss_count= 0
    total_count=0

    for line in pdb.splitlines():#Alle As mit koordinaten sind i ATOM eingetragen, aber AS hat mehrere ATOME
        if line.startswith("ATOM") and line[13:15]=="CA":#filtert nur NAch Atomen mit CA: jede AS hat 1 mal CA, also wird nur pro AS 1 mal gezählt!!!!korrekt
            total_count+=1
        elif line.startswith("HELIX"):
            init=int(line[21:25]) # int() da pdb textdatei ist
            end= int(line[33:37])#
            ss_count+=end-init+1 # wegen 0 basiert
        elif line.startswith("SHEET"):
            init= int(line[22:26])
            end=int(line[33:37])
            ss_count+=end-init +1
    return ss_count/total_count
        






    


def main():
    args = parser.parse_args()
    if args.output:
        os.makedirs(args.output, exist_ok=True)#prüft ob output gegeben ist, wenn ja macht es ein directory
    for id in args.id:#geht iids durch

        #alles in dict speichern
        pdb = download_pdb(id)
        if(args.output):     
            output_path = os.path.join(args.output, f"{id}.png")#jede ID als PNG name in kombination mit output directory von oben
            visualize_png(pdb, output_path) #packt jede ID als png in das output directory mit (skript+=f' write image png "{output}";')

        #fraction aufgabe
        fraction= Sek_Struk_fraction(pdb)
        print(f"{id}\tAnteil AS in Sekundaerstruktur\t{fraction:.4f}")

        #distances
        dist_ca,dist_cb=dist_Ca_Cb(pdb)#distanz zwischen CA ersten und letzten
        #dist_cb=dist_Ca_Cb(pdb)[1]#nur 2 einträge deswegen 0,1
        print(f"{id}\tAbstand C_alpha\t{dist_ca:.4f}")
        if dist_cb is not None:#falls es glycin sein sollte dann gibt es keine cb dist
            print(f"{id}\tAbstand C_beta\t{dist_cb:.4f}")

        x_length, y_length, z_length, volumen = bounding_box(pdb)
        print(f"{id}\tX-Groesse\t{x_length:.4f}")
        print(f"{id}\tY-Groesse\t{y_length:.4f}")

        print(f"{id}\tZ-Groesse\t{z_length:.4f}")
        print(f"{id}\tVolumen\t{volumen:.4f}")
              

        


    
main()