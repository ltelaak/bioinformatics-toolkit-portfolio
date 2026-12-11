#!/usr/bin/python3
import os
import argparse
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument('--input', required=True, type=argparse.FileType('r'))
args = parser.parse_args()

input_file = args.input
database = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3307")), user=os.environ["DB_USER"], database=os.environ["DB_NAME"], password=os.environ["DB_PASSWORD"])
cursor = database.cursor(buffered=True)

def parse_and_insert(input_file, cursor):
    with input_file:
        counter = 0
        in_seq_block = False
        curr_acs = []
        curr_organsims = []
        curr_keywords = []
        cur_sequence_lines = []
        for line in input_file:

            if line.startswith('AC'):     #ähnlich zu spkeyword aus blatt1
                curr_ac_line = line.rstrip().split('   ')[1].split('; ')
                curr_ac_line[-1] = curr_ac_line[-1][:-1]
                curr_acs.extend(curr_ac_line)
            
            elif line.startswith('OS'):
                organism_line = line.rstrip().split('   ')[1].rstrip('.')
                curr_organsims.append(organism_line)
            
            elif line.startswith('KW'):         #ähnlich zu spkeyword aus blatt1
                kw_line_list = line.rstrip().split('   ')[1].split('; ')
                kw_line_list[-1] = kw_line_list[-1][:-1]
                curr_keywords.extend(kw_line_list)
            
            elif line.startswith('SQ'):
                in_seq_block = True

            elif in_seq_block and line.startswith(' '):
                sequence_line = line.strip().replace(' ', '')
                cur_sequence_lines.append(sequence_line)

            elif line.startswith('//'):
                counter += 1
                #if counter > 5:
                #    break
                sequence = ''.join(cur_sequence_lines)
                ac = curr_acs[0]
                organism_full = ' '.join(curr_organsims)
                organism = organism_full.split(',')[0].split('(')[0].strip()

                #print(f"{ac}")
                #print(f"{organism}")
                #print(curr_keywords)
                #print(f"{sequence}")

                cursor.execute("SELECT quelle_id FROM Sequenz WHERE quelle_id = %s", (ac,))
                if cursor.fetchone():
                    print(f"{ac} already in databse, skipping")
                    in_seq_block = False
                    curr_acs = []
                    curr_organsims = []
                    curr_keywords = []
                    cur_sequence_lines = []
                    continue
                else:
                    cursor.execute("INSERT INTO Sequenz (sequenz, art, quelle_db, quelle_id, organismus) VALUES (%s, %s, %s, %s, %s)", (sequence, "Protein", "swissprot", ac, organism))
                    seq_id = cursor.lastrowid
                    
                    cursor.execute("INSERT INTO Protein (id) VALUES (%s)", (seq_id,))
                    cursor.execute("SELECT name FROM Organismus WHERE name = '{organism}'")
                    cursor.execute("INSERT IGNORE INTO Organismus (name) VALUES (%s)", (organism,))

                    for kw in curr_keywords:
                        cursor.execute("INSERT INTO Keywords (id, keyword) VALUES (%s, %s)", (seq_id, kw))
                    print(f"{ac} added")
                database.commit()
                
             
                in_seq_block = False
                curr_acs = []
                curr_organsims = []
                curr_keywords = []
                cur_sequence_lines = []
            


parse_and_insert(input_file, cursor)
cursor.close()
database.close()

        
    








