#!/usr/bin/biopython
import mycgi
import subprocess
import os

print("Content-type:text/html\n\n")

form = mycgi.Form()

keywords = form.getvalue('keywords')
kw_list = []
if keywords:
    kw_list = keywords.split(', ')
out = None

if 'spfile' in form:
    sp_file = form['spfile']
    
    out_file_path = os.path.join('../tmp', sp_file.filename)
    with open(out_file_path, 'wb') as out_file:
        while True:
            chunk = sp_file.file.read(100000)
            if not chunk:
                break
            out_file.write(chunk)

    out = subprocess.check_output(['python3', 'spkeyword.py', '--keyword'] + kw_list + ['--swissprot', f'{os.path.abspath(out_file_path)}'])

    if out != None:
        out = out.decode(errors='ignore')

html_start = """
<!DOCTYPE html>
<html>
    <head>
        <title>
            Homepage im Aufbau
        </title>
    </head>
        <body>
        """
html_end = """
        </body>
</html>"""

print(html_start)
if out is not None:
    print(f'<h2>{out}</h2>')
print(html_end)