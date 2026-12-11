#!/usr/bin/python3
from argparse import ArgumentParser
import argparse
import matplotlib.pyplot as plt
import os

parser = ArgumentParser()

parser.add_argument('--fasta', dest='fasta', required=True, type=argparse.FileType('r'))
parser.add_argument('--k', dest="k_list", type=int, nargs='+', required=True)
parser.add_argument('--start', dest="start", type=int)
args = parser.parse_args()

fasta = args.fasta
k_list = args.k_list
start = args.start

def unique(fasta, k_list, start=None):
    genome = read_fasta(fasta=fasta)
    k_mer_dicts = dict() # Dictionary der Form {k1: {k1mer1: header, ...}, ...}. Speichert für jedes k das jeweilige Output-Dictionary, in dem für jedes kmer den Header des Eintrags speichert, welches dieses kmer enthält.
    min_k = min(k_list)

    # Initialisieren von k_mer_dicts
    for k in k_list:
        k_mer_dicts[k] = dict()

    # Updated für jeden Eintrag die k_mer_dicts
    for (header, seq) in genome.items():
        i = 0 # Momentane Position, wenn start = None
        end = len(seq) - 1
        if start is not None:
            if start <= end - min_k + 1:
                update_kmer_dicts(k_list=k_list, k_mer_dicts=k_mer_dicts, i=start, seq=seq, header=header)
        else:
            while i <= end - min_k + 1:
                update_kmer_dicts(k_list=k_list, k_mer_dicts=k_mer_dicts, i=i, seq=seq, header=header)
                i += 1

    k_mer_uniq = dict()
    for (k, k_mer_dict) in k_mer_dicts.items():
        head_list = k_mer_dict.values()
        head_list = list(set([item for item in head_list if item is not None])) # Entfernen von Duplikaten Header und behalten aller Header, die nicht None sind (einzige Header, die das jeweilige k_mer enthalten); Übrig bleiben alle eindeutig identifizierbaren Sequenzen
        k_mer_uniq[k] = len(head_list) # Behalten nur der Länge der Header liste
    
    for (k, n_uniq) in k_mer_uniq.items():
        print(f'{k}\t{n_uniq}')
        
    # Logik fürs Plotten
    if start == 0 and os.path.basename(fasta.name) == 'U00096.ffn':
        plot_ecoli_start_kmers(k_mer_dict=k_mer_uniq, n_seqs=len(genome))
    else:
        plot_kmers(k_mer_dict=k_mer_uniq, n_seqs=len(genome))

# Gibt Dictionary in der Form {Header: Sequence, ...} aus einer Fasta zurück
def read_fasta(fasta):
    fasta_dict = dict()
    header = None
    
    for line in fasta:
        line = line.rstrip()
        if line.startswith('>'):
            header = line[1:]
            fasta_dict[header] = ''
        else:
            fasta_dict[header] += line
    return fasta_dict
    
# Updated das momentane k_mer_dict für den aktuellen Eintrag und aktuelle Position
def update_kmer_dicts(k_list, k_mer_dicts, i, seq, header):
    for k in k_list:
        curr_k_mer = seq[i:i+k] # Zu überprüfende kmer
        if len(curr_k_mer) == k: # Weiter nur, wenn das kmer auch noch "in bounds" ist
            curr_k_mer_dict = k_mer_dicts[k]
            # Fall: Man findet andere Sequenz, die dieses k-mer schon beinhaltet -> Verwerfen / Kmer muss nicht mehr berücksichtigt werden
            # Oder Wert des kmers wurde bereits auf None gesetzt (kmer ist schon in >= 2 Sequenzen gefunden worden) --> Ignorieren
            if curr_k_mer in curr_k_mer_dict and curr_k_mer_dict[curr_k_mer] != header:
                curr_k_mer_dict[curr_k_mer] = None
            # Fall: Kmer kommt noch nicht in einer Sequenz vor --> Header zu dem k-mer speichern
            elif curr_k_mer not in curr_k_mer_dict:
                curr_k_mer_dict[curr_k_mer] = header

# Plot Funktion für a)
def plot_kmers(k_mer_dict, n_seqs):
    x = sorted(k_mer_dict.keys())
    percs = [(k_mer_dict[k] / n_seqs) * 100 for k in x]
    plt.plot(x, percs)
    plt.scatter(x, percs)

    plt.xlabel('k (k-mer Länge)')
    plt.ylabel('% eindeutig identifizierbarer Gene')
    plt.title(f'Anteil eindeutig identifizierbarer Gene des Genoms\n{os.path.basename(fasta.name)} in Abhängigkeit der k-mer-Länge')
    plt.show()

# Plot Funktion für b)
def plot_ecoli_start_kmers(k_mer_dict, n_seqs):
    x = sorted(k_mer_dict.keys())
    percs = [(k_mer_dict[k] / n_seqs) * 100 for k in x]
    plt.plot(x, percs)
    plt.scatter(x, percs)

    plt.xlabel('Anzahl sequenzierter Basen ab Genanfang (k)')
    plt.ylabel('% eindeutig identifizierbarer Gene')
    plt.title(f'Anteil eindeutig identifizierbarer Gene des e.coli Genoms\nin Abhängigkeit der sequenzierter Basen ab Genanfang')
    plt.show()

unique(fasta=fasta, k_list=k_list, start=start)

