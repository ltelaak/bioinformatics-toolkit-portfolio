import urllib.request
import argparse
import subprocess#um die jmol.jar aufzurufen
from dotenv import load_dotenv
load_dotenv()
import os#zum löschen
import tempfile#für pdb und jmol

parser=argparse.ArgumentParser()
parser.add_argument('--id',required=True)
parser.add_argument('--output',type=str)#wir wllen nur den pfad zum foto
parser.add_argument('--html',action='store_true')
parser.add_argument('--colorize',action='store_true')

def download_pdb(id): #aus get_pdb.py
    url=f"https://files.rcsb.org/download/{id}.pdb"#lädt die pdb aus dem internet
    data=urllib.request.urlopen(url) # type: ignore
    return data.read().decode('utf-8')


def visualize_png(pdb,output,colourized):#pdp ist inhalt, 
    pdb_file=tempfile.NamedTemporaryFile(mode='w',delete=False, suffix='.pdb')#erstellt temporäre pdb datei
    pdb_file.write(pdb)# schreibt pdb in die datei
    pdb_file.close()    #schließen zum lesen
    pdb_path=pdb_file.name      #pfad zur datei

    skript=f'load "{pdb_path}";'#lädt die pdb datei in jmol
    skript+=' cartoon only;'
    if colourized:
        skript+=' color structure;'
    skript+=f' write image png "{output}";'#speichert bild

    skript_file=tempfile.NamedTemporaryFile(mode='w',delete=False)#erstellt temp skript datei
    skript_file.write(skript)
    skript_file.close()
    skript_path=skript_file.name

    subprocess.run(['java','-jar',os.environ["JMOL_JAR"],'-n','-s',skript_path])#jmol als teilprozess extern, -n no gui,-s sagt dass das nächste argument ein script ist. script ist textdatei mit jmol befehlen

    os.remove(pdb_path) #Wichtig!!! löscht temp files
    os.remove(skript_path)

def visualize_html(pdb,output,colourized):#JSmol nötig für html
    j_mol_script= 'cartoon only;'
    if colourized:
        j_mol_script+=' color structure;'

    html=f'''<!DOCTYPE html>
<html lang="en">
<head>
    <script src="https://chemapps.stolaf.edu/jmol/jsmol/JSmol.min.js"></script>#lädt jsmol als javascript
</head>
<body>
<pre id = "pdbData" style="display:none;">{pdb}</pre>
<script>
var Info = {{width:600,height:400,j2sPath:"https://chemapps.stolaf.edu/jmol/jsmol/j2s",use:"HTML5",
script:"load inline '" + document.getElementById('pdbData').textContent + "'; {j_mol_script}"}};
document.write(Jmol.getAppletHtml("jmolApplet0", Info));
</script>
</body>
</html>'''
    open(output,'w').write(html)

    

    

def main():
    args=parser.parse_args()
    pdb=download_pdb(args.id)
    if args.html:
        output = args.output if args.output else f"{args.id}.html"#prüft nach html
        visualize_html(pdb, output, args.colorize)
    else:
        output = args.output if args.output else f"{args.id}.png"#wenn nichtr dann png
        visualize_png(pdb, output, args.colorize)
  

    
main()

