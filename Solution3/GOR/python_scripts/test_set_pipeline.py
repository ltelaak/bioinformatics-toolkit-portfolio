#!/usr/bin/python3

from argparse import ArgumentParser
import os
import subprocess

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


parser = ArgumentParser()

parser.add_argument('--train-set', dest='train_set', required=True)
parser.add_argument('--test-set', dest='test_set', required=True)
parser.add_argument('--window-size', dest='window_size', default=17)

args = parser.parse_args()

train_set = args.train_set
test_set = args.test_set
window_size = args.window_size

result_dir = f'{PROJECT_ROOT}/Solution3/GOR/datasets/test_set/results/{window_size}'
train_jar_path = f'{PROJECT_ROOT}/Solution3/finaljars/train.jar'
predict_jar_path = f'{PROJECT_ROOT}/Solution3/finaljars/predict.jar'
val_jar_path = f'{PROJECT_ROOT}/Solution3/finaljars/validateGor.jar'

for method in ['gor1', 'gor3', 'gor4']:
    model_dir_path = os.path.join(result_dir, 'model_files')
    model_path = os.path.join(model_dir_path, f'{method}_model.txt')
    os.makedirs(model_dir_path, exist_ok=True)
    subprocess.call(['java', '-jar', train_jar_path, '--db', train_set, '--method', method, '--model', model_path, '--window-size', str(window_size)])

    pred_dir_path = os.path.join(result_dir, 'predictions')
    pred_path = os.path.join(pred_dir_path, f'{method}.prd')
    os.makedirs(pred_dir_path, exist_ok=True)

    # Predict Script
    with open(pred_path, 'w') as f_out:
        subprocess.call(['java', '-jar', predict_jar_path, '--model', model_path, '--seq', ' ', '--format', 'txt', '--for-validation', test_set, '--window-size', str(window_size)], stdout=f_out)

    sum_path = os.path.join(result_dir, f'{method}.sum')
    detailed_path = os.path.join(result_dir, f'{method}.detailed')

    subprocess.call(['java', '-jar', val_jar_path, '-p', pred_path, '-r', test_set, '-f', 'txt', '-s', sum_path, '-d', detailed_path])

