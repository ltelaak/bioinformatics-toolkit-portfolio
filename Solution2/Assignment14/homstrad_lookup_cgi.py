#!/usr/bin/python3

import cgi
import os
import subprocess
import html
import sys
import re

print("Content-type:text/html; charset=utf-8")
print()

form = cgi.FieldStorage()

pdb1 = (form.getvalue("PDB-ID1", "") or "").strip()
pdb2 = (form.getvalue("PDB-ID2", "") or "").strip()

pat = r'^[A-Za-z0-9]{5}$'

if pdb1 and not re.match(pat, pdb1):
    print("<link rel=stylesheet href=default.css> <div class = main>")
    print("<a href='homstrad_lookup_cgi.py'>Zurück</a>")
    print("<p>Ungültige PDB-ID1</p>")
    print("</div>")
    raise SystemExit

if pdb2 and not re.match(pat, pdb2):
    print("<link rel=stylesheet href=default.css><div class = main>")
    print("<a href='homstrad_lookup_cgi.py'>Zurück</a>")
    print("<p>Ungültige PDB-ID2</p>")
    print("</div>")
    raise SystemExit

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CORE_SKRIPT = os.path.join(SCRIPT_DIR, "homstrad_lookup.py")

if not pdb1:
    print("""
    <html>
    <head><meta charset="utf-8"><title>Homstrad Lookup</title></head>
          <link rel="stylesheet" href="default.css">
    <body>
        <div class = header>
        <h1>Homstrad Lookup</h1>
        </div>
        <div class = main>
        <form method="get" action="homstrad_lookup_cgi.py">
        <label>PDB-ID 1:</label>
        <input type="text" name="PDB-ID1" required>
        <br>
        <label>PDB-ID 2 (optional):</label>
        <input type="text" name="PDB-ID2">
        <br>
        <button type="submit">Suchen</button>
        </form>
        </div>
        
          <nav class = "navigation">
                <h2>Navigation:</h2>
                <ul>
                    <li><a href="mainWebsite.html">Home</a></li>
                    <li><a href="spkeyword.html"> spkeyword</a></li>
                    <li><a href="genome2orfCGI.py">genome2protein</a></li>
                    <li><a href="acsearchCGI.py">AC Search</a></li>
                    <li><a href="genome_length_cgi.py">Genome Length</a></li>
                    <li><a href="psscan.cgi">PSScan</a></li>
                    <li><a href="homstrad_lookup_cgi.py">Homstrad Lookup</a></li>
                </ul>
            </nav>
    </body>
    </html>
          """)
    raise SystemExit

cmd = [sys.executable, CORE_SKRIPT, "--pdb1", pdb1]
if pdb2:
    cmd += ["--pdb2", pdb2]

result = subprocess.run(
    cmd,
    stdout = subprocess.PIPE,
    stderr = subprocess.STDOUT,
    universal_newlines= True
)


print("""<!DOCTYPE html>
<html>
  <head><meta charset="utf-8"><title>Homstrad Ergebnis</title></head>
      <link rel="stylesheet" href="default.css">
  <body>
    <div class = header>
    <a href="homstrad_lookup_cgi.py">Zurück</a>
    <h1>Homstrad Ergebnis</h1>
    </div>
    <div class = out>
    <p><b>PDB1:</b> %s%s</p>
    <pre>%s</pre>
    </div>
  </body>
</html>
""" % (
    html.escape(pdb1),
    (" &nbsp; <b>PDB2:</b> " + html.escape(pdb2)) if pdb2 else "",
    html.escape(result.stdout)
))