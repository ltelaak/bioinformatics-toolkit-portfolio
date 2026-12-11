#!/usr/bin/python3

import os
from argparse import ArgumentParser
import argparse
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser = ArgumentParser()

parser.add_argument('--id', dest='ids', nargs='+', required=True)
parser.add_argument('--source', dest="source", required=True)
parser.add_argument('--output', dest="out_path")
args = parser.parse_args()

ids = args.ids
source = args.source
out_path = args.out_path

def get_seq(ids, source, out_path=None):
    db = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"], port=int(os.getenv("DB_PORT", "3307")))
    cursor = db.cursor()
    out_string = ''
    query = 'SELECT sequenz, quelle_id FROM Sequenz WHERE quelle_id=%s and quelle_db=%s'
    val = [(q_id, source) for q_id in ids]
    for v in val:
        cursor.execute(query, v)
        result_list = cursor.fetchall()
        for seq, s_id in result_list:
            out_string += f'>{s_id}\n{seq}\n'

    if out_path is not None:
        with open(out_path, 'w') as out_file:
            out_file.write(out_string)
    else:
        print(out_string)    
    db.close()

get_seq(ids, source, out_path)
