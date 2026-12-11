import subprocess
import os
from argparse import ArgumentParser

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents
    if (p / "Solution3").is_dir()
)


parser = ArgumentParser()

parser.add_argument('--window-size', dest='window_size', default=17, type=int)

args = parser.parse_args()

window_size = args.window_size

pred_dir_path = f'{PROJECT_ROOT}/Solution3/GOR/cv_files/w_{window_size}/cv_pred_files'
seclib_dir_path = f'{PROJECT_ROOT}/Solution3/GOR/cv_files/cv_seclib_files'
model_dir_path = f'{PROJECT_ROOT}/Solution3/GOR/cv_files/w_{window_size}/cv_model_files'
train_jar_path = f'{PROJECT_ROOT}/Solution3/finaljars/train.jar'
predict_jar_path = f'{PROJECT_ROOT}/Solution3/finaljars/predict.jar'
val_jar_path = f'{PROJECT_ROOT}/Solution3/finaljars/validateGor.jar'

for fold_idx in range(1, 6):
    for method in ['gor1', 'gor3', 'gor4']:
        train_seclib_path = os.path.join(seclib_dir_path, f'train_split_{fold_idx}_CB513DSSP.seclib')
        val_seclib_path = os.path.join(seclib_dir_path, f'val_split_{fold_idx}_CB513DSSP.seclib')
        model_method_dir = os.path.join(model_dir_path, method)
        os.makedirs(model_method_dir, exist_ok=True)
        model_path = os.path.join(model_method_dir, f'split_{fold_idx}_{method}_model')

        # Train Script
        subprocess.call(['java', '-jar', train_jar_path, '--db', train_seclib_path, '--method', method, '--model', model_path, '--window-size', str(window_size)])

        pred_method_dir = os.path.join(pred_dir_path, method)
        os.makedirs(pred_method_dir, exist_ok=True)
        pred_path = os.path.join(pred_method_dir, f'split_{fold_idx}_{method}.prd')
        
        # Predict Script
        with open(pred_path, 'w') as f_out:
            subprocess.call(['java', '-jar', predict_jar_path, '--model', model_path, '--seq', ' ', '--format', 'txt', '--for-validation', val_seclib_path, '--window-size', str(window_size)], stdout=f_out)

        gor5_method_dir = os.path.join(pred_dir_path, 'gor5', method)
        os.makedirs(gor5_method_dir, exist_ok=True)
        pred_path_gor5 = os.path.join(gor5_method_dir, f'fold_{fold_idx}_gor5{method}.prd')
        with open(pred_path_gor5, 'w') as f_out:
            subprocess.call(['java', '-jar', predict_jar_path, '--model', model_path, '--maf', f'{PROJECT_ROOT}/Solution3/GOR/datasets/cb513/CB513MultipleAlignments', '--format', 'txt', '--for-validation', val_seclib_path, '--window-size', str(window_size)], stdout=f_out)

        sum_dir_path = f'{PROJECT_ROOT}/Solution3/GOR/cv_files/w_{window_size}/cv_val_summary/'
        detailed_dir_path = f'{PROJECT_ROOT}/Solution3/GOR/cv_files/w_{window_size}/cv_val_detailed/'

        sum__method_path = os.path.join(sum_dir_path, method)
        detailed_method_path = os.path.join(detailed_dir_path, method)

        os.makedirs(sum__method_path, exist_ok=True)
        os.makedirs(detailed_method_path, exist_ok=True)

        sum_path = os.path.join(sum__method_path, f'split_{fold_idx}_{method}.sum')
        detailed_path = os.path.join(detailed_method_path, f'split_{fold_idx}_{method}.detailed')

        gor5_sum_method_path = os.path.join(sum_dir_path, 'gor5', method)
        gor5_detailed_method_path = os.path.join(detailed_dir_path, 'gor5', method)

        os.makedirs(gor5_sum_method_path, exist_ok=True)
        os.makedirs(gor5_detailed_method_path, exist_ok=True)

        gor5_sum_path = os.path.join(gor5_sum_method_path, f'fold_{fold_idx}_gor5{method}.sum')
        gor5_detailed_path = os.path.join(gor5_detailed_method_path, f'fold_{fold_idx}_gor5{method}.detailed')
        
        # Validation Script
        # Normal GOR I, III, IV
        subprocess.call(['java', '-jar', val_jar_path, '-p', pred_path, '-r', val_seclib_path, '-f', 'txt', '-s', sum_path, '-d', detailed_path])

        # GOR V
        subprocess.call(['java', '-jar', val_jar_path, '-p', pred_path_gor5, '-r', val_seclib_path, '-f', 'txt', '-s', gor5_sum_path, '-d', gor5_detailed_path])