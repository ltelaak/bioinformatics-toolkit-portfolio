import os
import argparse
import mysql.connector

from dotenv import load_dotenv

load_dotenv()

parser=argparse.ArgumentParser()
parser.add_argument('--id', dest='id_list', required=True, nargs='+')
parser.add_argument('--output', type=str)

args = parser.parse_args()

id_list = args.id_list
output = args.output

def seclib_from_tuples(tuple_list, output):
    with open(output, 'w') as out:
        for res in tuple_list:
            if res[1] == '':
                out.write(f'>{res[0]}\nAS {res[3]}\nSS {res[2].replace("-", "")}\n\n')
            else:
                out.write(f'>{res[0]}_{res[1]}\nAS {res[3]}\nSS {res[2].replace("-", "")}\n\n')

def seclib_from_db(id_list, output):
    db = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"], port=int(os.getenv("DB_PORT", "3306")))
    cursor = db.cursor()
    param_list = ', '.join('%s' for db_id in id_list)

    query = f'''
        SELECT pdb_id, pdb_chain, secondary_structure_sequence, sequenz FROM Sequenz 
        JOIN SecondaryStructure ON SecondaryStructure.sequence_id = Sequenz.id
        WHERE pdb_id IN ({param_list})
    '''

    cursor.execute(query, id_list)
    results = cursor.fetchall()

    seclib_from_tuples(results, output)

seclib_from_db(id_list, output)