#!/usr/bin/env python3

import cgi
import subprocess
import sys
import os

print("Content-Type: text/html\n")

print("""
<html>
<head><title>Genome Report Suche</title></head>
<body>
<h1>Genome Report Suche</h1>
""")

form = cgi.FieldStorage()
dir = os.path.dirname(os.path.abspath(__file__))

if "regex" in form:
    regex_input = form.getvalue("regex")
    regex_list = []
    for p in regex_input.split('"'):
        if p.strip():
            regex_list.append(p)
    regex_string = ''
    for r in regex_list:
        regex_string += '"' + r + '" '

    result = subprocess.run(["python3", os.path.join(dir, "genome_length.py"), "--organism"]+ regex_list, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)

    print("<h2>Gefundene Organismen:</h2>")
    print("<p>Full Name \t Size (Mb)</p>")
    print("<pre>")
    print(result.stdout)
    print(result.stderr)
    print("</pre>")
    print("<a href='genome_length_cgi.py'>Zurück zum Start</a>")

else:
    print("""
        <h4>Suche nach vollständig sequenzierten bakteriellen Genomen</h4>
    <form method="POST">
        <h6>Welche Organismen suchen Sie?</h6>
        <p>Mehrere Regex möglich, jeden in Anführungszeichen und mit Leerzeichen trennen</p>
        <p>Beispiel: "^Renibacterium salmoninarum$" "^Halomonas alkalicola$"</p>
        <input type="text" name="regex" size="100">
        <input type="submit" value="Suchen">
    </form>
    """)

print("</body></html>")
