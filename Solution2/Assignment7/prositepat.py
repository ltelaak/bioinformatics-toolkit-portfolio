import os
import argparse
import sys
import re
import urllib.request
import mysql.connector

from dotenv import load_dotenv

load_dotenv()



parser=argparse.ArgumentParser() #"-" als parameter(kommandozeile wird automatisch behandelt, wenn für input, "-" genimmen wird)
parser.add_argument("--fasta", type=argparse.FileType('r'))#Filetype behandelt "-" als STdIn
parser.add_argument("--pattern")
parser.add_argument("--web")
parser.add_argument("--extern", action='store_true') # bonus task
parser.add_argument("-o",type=argparse.FileType('w'),default=sys.stdout)#optional, daher "-" vor dem o
parser.add_argument("--db",action='store_true')#für db eingaben, default ist root, action ist eine flag, die true ist wenn --db übergeben


#yield anstatt return um sequenzen nacheinander zu behandeln(nicht alles muss gleichzeitigeingelesen werden)
def parse_fasta(file):
    header=None
    sequence = []
    for line in file:
        if line.startswith('>'):
            if header is not None: #damit bei zeile 1 nicht nach der vorherigen sequenz gesucht wird wegen yield
                yield (header, ''.join(sequence))#fügt sequenzzeilen zusammen
                sequence=[] #für die nächste sequenz leeren
            header = line[1:].strip()
        else:
            sequence.append(line.strip())#liste von sequenzzeilen
    yield(header, ''.join(sequence))#für die letzte sequenz

def prosite_to_regex(pattern):#String
    i=0
    result=[]
    while i<len(pattern):

        if pattern[i]=='-':
            i+=1
            continue
    
        elif pattern[i]== '<':#anfang einer sequenz
            token='^'
            i+=1
        elif pattern[i]=='>':#ende einer sequenz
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

        if token in ('^','$'):#anfang und ende einer sequenz regex 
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
        m= re.search(regex_string,sequence[pos:]) #sucht nach regex pattern in teilstring
        if m is None:
            break
        results.append((m.start()+pos +1,m.end()+pos,m.group()))#+pos bringt den read in gesamt kontext, end ist schon 1 basiert
        pos= m.start()+pos +1 #setzt pos auf 1 nach letztem anfang eines matches
    return results
#def pat_in_sequence(genome,pattern): #findall recht nicht wegen überlappenden matches, daher lookahead
    #return len(re.findall('(?={})'.format(pattern), genome))

def fetch_pattern(prosite_id): #prosite pattern runterladen
    url=f"https://prosite.expasy.org/{prosite_id}.txt"
    response=urllib.request.urlopen(url)
    text=response.read().decode('utf-8') #wandelt bytes in strings
    for line in text.splitlines():
        if line.startswith("PA"):
            return line[5:].rstrip('.')
        

#Database ASSIGNMENT 2
#verwendet weiterhin def prosite_to_regex(pattern), aber nicht find_occuraces
def search_db(pattern):#nimmt regex als input
    connection = mysql.connector.connect(#connect zur db
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3307")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"])
    cursor = connection.cursor()#cursor als db navigator
    cursor.execute("SELECT s.quelle_id,s.sequenz FROM Sequenz s JOIN Protein p ON s.id=p.id" \
    " WHERE s.sequenz REGEXP %s", (pattern,))#sql query
    results = cursor.fetchall()#gibt quelle und GANZE sequenz zurück, die regex pattern matchen
    cursor.close()
    connection.close()
    return results
       



        

def main():
    args= parser.parse_args()
    if args.pattern:
        pattern= args.pattern
    elif args.web:
          pattern= fetch_pattern(args.web)
    regex_string= prosite_to_regex(pattern)   
    if args.db:
        for quelle_id, sequenz in search_db(regex_string):
            args.o.write(f'{quelle_id}\t{sequenz}\n')
    else:
      
        for header, sequence in parse_fasta(args.fasta):
            hits= find_occurances(sequence,regex_string)
            if hits:
                for start, end, text in hits:
                    args.o.write(f'{header}\t{start}\t{text}\n')#ausgabe im passenden format:Standartmäßig kommandozeile wegen -o


main()


#ID   ATP_GTP_A; PATTERN.
#AC   PS00017;
#DT   01-APR-1990 CREATED; 01-APR-1990 DATA UPDATE; 01-NOV-1990 INFO UPDATE.
#DE   ATP/GTP-binding site motif A (P-loop).
#PA   [AG]-x(4)-G-K-[ST]. an der 5, stelle gehts los
#CC   /SKIP-FLAG=TRUE;
#CC   /VERSION=1;
#PR   PRU00499;
#DO   PDOC00017;


#pip3.13 install mysql-connector-python --break-system-packages

