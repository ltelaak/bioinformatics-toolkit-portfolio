#!/usr/bin/env python3

import cgi
import os
import subprocess
import html
import sys

print("Content-type:text/html; charset=utf-8")
print()

form = cgi.FieldStorage()

ac = form.getvalue("ac", "").strip()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
acsearch_path = os.path.join(SCRIPT_DIR, "acsearch.py")


if not ac:
    print("""<!DOCTYPE html>
          <html>
            <head><title>AC Search</title></head>
            <body>
                <h1>AC Search</h1>
                <p>Bitte geben Sie eine gültige AC-Nummer ein.</p>
                <form method="get" action="acsearchCGI.py">
                    <label>Accession Code:</label>
                    <input type="text" name="ac" required>
                    <button type="submit">Suchen</button>
                </form>
            </body>
          </html>""")
    raise SystemExit

result = subprocess.run(
    [sys.executable, acsearch_path, "--ac", ac],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    universal_newlines=True
)

print("""<!DOCTYPE html>
      <html>
        <head><title>AC Search Result</title></head>
        <body>
            <a href="acsearchCGI.py">Zurück zur Suche</a>
            <h1>AC Search Result</h1>
            <p><b>AC:</b> %s</p>
            <pre>%s</pre>
        </body>
      </html>
      """ % (html.escape(ac), html.escape(result.stdout)))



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