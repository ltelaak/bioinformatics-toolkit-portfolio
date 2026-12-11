#!/usr/bin/env python3

import re
import urllib.request
import cgi

print("Content-Type: text/html")
print() #trennt header von body, sonst wird alles als header behandelt
def parse_fasta(file):
    header=None
    sequence = []
    for line in file:
        if line.startswith('>'):
            if header is not None: #damit bei zeile 1 nicht nach der vorherigen sequenz gesucht wird wegen yield
                yield (header, ''.join(sequence))
                sequence=[] #für die nächste sequenz leeren
            header = line[1:].strip()
        else:
            sequence.append(line.strip())
    yield(header, ''.join(sequence))#für die letzte sequenz

def prosite_to_regex(pattern):#String
    i=0
    result=[]
    while i<len(pattern):

        if pattern[i]=='-':
            i+=1
            continue
    
        elif pattern[i]== '<':
            token='^'
            i+=1
        elif pattern[i]=='>':
            token='$'
            i+=1

        elif pattern[i]=='[':
            end=pattern.index(']',i)#sucht nach nächstem ] also dem ende einer kette ab pos i!!!
            token = pattern[i:end+1]#nimmt de ausschnitt
            i=end+1
        elif pattern[i]=='{':
            end = pattern.index('}', i)
            token= pattern[i:end+1]
            i= end+1
        else:
            token=pattern[i]
            i+=1
        if i<len(pattern) and pattern[i]=='(':
            end= pattern.index(')',i)
            count=pattern[i+1:end]#nur zahl
            i=end+1
        else: count=None

        if token in ('^','$'):
            base=token
        elif token.startswith('{'):
            base = '[^'+token[1:-1]+']'#-1 bedeutet das letzte zeichen
        elif token.startswith('['):
            base = token
        elif token.lower()=='x':
            base ='.'
        else: base = token       #bei normalem buchstaben

        if count is None:      #man kann base ud count kombinieren, da base nicht überschrieben wird, wenn ( für count kommt
            result.append(base)
        
        else: result.append(base+'{'+count+'}')

    return ''.join(result)
def find_occurances(sequence,regex_string):
    results=[]
    pos=0
    while pos<len(sequence):
        m= re.search(regex_string,sequence[pos:]) #sucht nach regex pattern
        if m is None:
            break
        results.append((m.start()+pos +1,m.end()+pos,m.group()))#+pos bringt den read in gesamt kontext
        pos= m.start()+pos +1
    return results
def fetch_pattern(prosite_id): #prosite pattern runterladen
    url=f"https://prosite.expasy.org/{prosite_id}.txt"
    response=urllib.request.urlopen(url)
    text=response.read().decode('utf-8') #wandelt bytes in strings
    for line in text.splitlines():
        if line.startswith("PA"):
            return line[5:].rstrip('.')

form = cgi.FieldStorage()
mode = form.getvalue('mode', 'pattern')
query = form.getvalue('query', '')
fasta_text = form['fasta_file'].file.read().decode('utf-8') if 'fasta_file' in form and form['fasta_file'].filename else ''

print("""<!DOCTYPE html>.        #print als html.
<html>
<head>
  <meta charset="utf-8">
  <title>Prosite Pattern Scanner</title>
  <link rel="stylesheet" href="../Assignment3/main.css">
</head>
<body>
<section class="header">
  <h1>Prosite Pattern Scanner</h1>
  <p>Suche nach Prosite Pattern in FASTA file.</p>
</section>

<nav class="navigation">
  <h2>Navigation:</h2>
  <ul>
    <li><a href="../Assignment3/mainWebsite.html">Home</a></li>
  </ul>
</nav>

<section>
  <h2>Eingabe</h2>
  <form action="psscan.cgi" method="post" enctype="multipart/form-data">
    <label><strong>FASTA-Datei hochladen:</strong></label><br>
    <input type="file" name="fasta_file">
    <br><br>

    <label><strong>Pattern-Eingabe:</strong></label><br>
    <input type="radio" name="mode" value="pattern" checked> Pattern&nbsp;&nbsp;
    <input type="radio" name="mode" value="web"> PROSITE-ID<br><br>

    <input type="text" name="query" size="50">
    <br><br>

    <input type="submit" value="Abgeben">
  </form>
</section>
<hr>
""")

if fasta_text and query:#main methode die ergebnisse als html zurückgibt
    if mode == "web":
        pattern = fetch_pattern(query)
    else:
        pattern = query
    regex_string = prosite_to_regex(pattern)
    print("<h3>Ergebnisse:</h3><pre>")
    for header, sequence in parse_fasta(fasta_text.splitlines(keepends=True)):
        for start, end, text in find_occurances(sequence, regex_string):
            print(f"{header}\t{start}\t{text}")
    print("</pre>")
print("</body></html>")


    
