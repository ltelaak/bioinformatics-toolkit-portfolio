import urllib.request
import urllib.error
import json
from argparse import ArgumentParser

parser = ArgumentParser()
parser.add_argument('--id', dest='id_list', required=True, nargs='+')
parser.add_argument('--output', type=str)

args = parser.parse_args()

id_list = args.id_list
output = args.output

def generate_seclib(uniprot_id):
    url = f"https://rest.uniprot.org/uniprotkb/{uniprot_id}.json"
    
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode('utf-8'))
    
    sequence = data.get('sequence', {}).get('value', '')
    seq_length = len(sequence)
    if seq_length == 0:
        return "Fehler: Keine Sequenz in den Daten gefunden."
    
    ss_array = ['C'] * seq_length
    
    features = data.get('features', [])
    for feature in features:
        f_type = feature.get('type')
        if f_type in ['Helix', 'Beta strand']:
            start = feature['location']['start']['value'] - 1
            end = feature['location']['end']['value']
            
            ss_char = 'H' if f_type == 'Helix' else 'E' 
            
            for i in range(start, end):
                if i < seq_length:
                    ss_array[i] = ss_char
                    
    ss_string = "".join(ss_array)
    
    seclib_output = f">{uniprot_id}\nAS {sequence}\nSS {ss_string}\n\n"
    
    return seclib_output

with open(output, 'a') as out:
    for u_id in id_list:
        out.write(generate_seclib(u_id))