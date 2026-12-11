#!/usr/bin/env python3

import cgi
import os
import subprocess
import html
import sys

BASE_DIR = os.path.dirname(__file__)
UPLOAD_DIR = os.path.join(BASE_DIR, "..", "uploads")
UPLOAD_DIR = os.path.abspath(UPLOAD_DIR)

os.makedirs(UPLOAD_DIR, exist_ok=True)

print("Content-Type: text/html; charset=utf-8")
print()

form = cgi.FieldStorage()

# Eingabe-Container, sammelt inputs und schickt bei submit URL

upload_form = """<h2>Bitte laden Sie die benötigten Dateien hoch:</h2>
            <form action="genome2orfCGI.py" method="post" enctype="multipart/form-data">
                <label>Genom-file (FASTA-Format):</label>
                <input type="file" name="organism" accept =".fasta,.fa,.fna">

                <label>Feature-table (tsv-format):</label>
                <input type="file" name="features" accept =".txt,.tsv">

                <button type="submit">Upload</button>
            </form>
            
            <nav class = "navigation">
                <h2>Navigation:</h2>
                <ul>
                    <li><a href="mainWebsite.html">Home</a></li>
                    <li><a href="spkeyword.html"> spkeyword</a></li>
                    <li><a href="genome2orfCGI.py">genome2protein</a></li>
                    <li><a href="tool3.html">Tool 3</a></li>
                </ul>
            </nav>"""

print (
"""<!DOCTYPE html>
    <html>
        <head>
        <title>Genome2Protein</title>

    </head>
    <body>
        <h1>Genome2Protein</h1>
            <p>Hier können Sie die ORFs eines bakteriellen Genoms extrahieren lassen.</p>"""
)

if "organism" not in form or "features" not in form:
    print(upload_form)
    print("</body></html>")
    raise SystemExit

org_item = form["organism"] 
feat_item = form["features"]

#prüfen: sind Dateien wirklich ausgewählt
if not getattr(org_item, 'filename', None) or not getattr(feat_item, 'filename', None):
    print("<p> Bitte laden Sie beide Dateien hoch.</p>")
    print('<a class="btn" href="genome2orfCGI.py">Zurück zum Upload</a>')
    print("</body></html>")
    raise SystemExit

#strippem des paths auf den filename
org_filename = os.path.basename(org_item.filename)
feat_filename = os.path.basename(feat_item.filename)

#entwickeln des gesamten paths
save_path_org= os.path.join(UPLOAD_DIR, org_filename)
save_path_feat= os.path.join(UPLOAD_DIR, feat_filename)

#speichern der Dateien auf dem Server 
with open(save_path_org, 'wb') as out:
    out.write(org_item.file.read())

with open(save_path_feat, 'wb') as out:    
    out.write(feat_item.file.read())  

#Pipe über alle drei Skripte
p1 = subprocess.Popen([sys.executable, os.path.join(BASE_DIR, "genome2orf.py"), '--organism', save_path_org, '--features', save_path_feat], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

p2 = subprocess.Popen([sys.executable, os.path.join(BASE_DIR, "dna2mrna.py"), '--fasta', '-' ], stdin=p1.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p1.stdout.close()

p3 = subprocess.Popen([sys.executable, os.path.join(BASE_DIR, "mrna2aa.py"), '--fasta', '-' ], stdin=p2.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p2.stdout.close()


out , err3 = p3.communicate()

err1 = p1.stderr.read()
err2 = p2.stderr.read()

# Gibt exit code zurück wenn dieser != 0 dann Fehler
rc3 = p3.returncode
rc2 = p2.wait()
rc1 = p1.wait()




if rc1 != 0 or rc2 != 0 or rc3 != 0:
    allerr = (err1 or b'') + (err2 or b"") + (err3 or b"")
    print("<h2>Fehler beim Ausführen des Skriptes</h2>")
    print("<pre>" + html.escape(allerr.decode('utf-8', errors = "replace")) + "</pre>")
    print('<p><a class="btn" href="genome2orfCGI.py">Neue Datei hochladen</a></p>')
    print("</body></html>")
    raise SystemExit


print('<a class="btn" href="genome2orfCGI.py">Zurück</a>')
print("<h2>Extrahierte Proteine:</h2>")
print("<pre>" + html.escape(out.decode("utf-8", errors="replace")) + "</pre>")


print("""<nav class = "navigation">
                <h2>Navigation:</h2>
                <ul>
                    <li><a href="mainWebsite.html">Home</a></li>
                    <li><a href="spkeyword.html"> spkeyword</a></li>
                    <li><a href="genome2orfCGI.py">genome2protein</a></li>
                    <li><a href="tool3.html">Tool 3</a></li>
                </ul>
            </nav>"""
)
print("</body></html>")