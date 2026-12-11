#!/usr/bin/python3

from argparse import ArgumentParser
import os
import random

parser = ArgumentParser()

parser.add_argument('--seclib', dest='seclib_path', required=True, type=str)
parser.add_argument('--n_splits', dest='n_splits', required=True, type=int)
parser.add_argument('--out-folder', dest='out_path', required=True)

args = parser.parse_args()

seclib_path = args.seclib_path
n_splits = args.n_splits
out_path = args.out_path

def read_seclib(seclib_path):
    record_dict = dict()
    with open(seclib_path, 'r') as f:
        for line in f:
            if line.startswith('>'):
                curr_id = line[1:].strip()
            elif line.startswith('AS'):
                curr_seq = line[3:].strip()
            elif line.startswith('SS'):
                curr_ss = line[3:].strip()
                record_dict[curr_id] = (curr_seq, curr_ss)
    return record_dict

def write_seclib(out_path, ids, records):
    with open(out_path, 'w') as out:
        for rec_id in ids:
            seq, ss = records[rec_id]
            out.write(f'> {rec_id}\n')
            out.write(f'AS {seq}\n')
            out.write(f'SS {ss}\n\n')

def create_crossval_sets(seclib_path, n_splits, out_path):
    records = read_seclib(seclib_path=seclib_path)
    id_list = list(records.keys())
    random.shuffle(id_list)

    folds = create_folds(n_splits=n_splits, id_list=id_list)

    split_dict = create_train_val_sets(folds=folds, n_splits=n_splits)
    
    for split_idx, (train_ids, val_ids) in split_dict.items():
        train_path = os.path.join(out_path, f'train_split_{split_idx}_{os.path.splitext(os.path.basename(seclib_path))[0]}.seclib')
        val_path = os.path.join(out_path, f'val_split_{split_idx}_{os.path.splitext(os.path.basename(seclib_path))[0]}.seclib')

        write_seclib(train_path, train_ids, records)
        write_seclib(val_path, val_ids, records)

        
def create_folds(n_splits, id_list):
    fold_size = len(id_list) // n_splits
    rest = len(id_list) % n_splits
    folds = list()
    start_idx = 0

    for i in range(n_splits):
        if i < rest:
            extra = 1 
        else:
            extra = 0
        end_idx = start_idx + fold_size + extra
        folds.append(id_list[start_idx:end_idx])
        start_idx = end_idx

    return folds

def create_train_val_sets(folds, n_splits):
    split_dict = {i + 1 : None for i in range(n_splits)}
    for i in range(n_splits):
        val_ids = folds[i]
        train_ids = list()

        for j in range(n_splits):
            if j == i:
                continue
            train_ids.extend(folds[j])
        split_dict[i + 1] = (train_ids, val_ids)
    return split_dict

create_crossval_sets(seclib_path=seclib_path, n_splits=n_splits, out_path=out_path)