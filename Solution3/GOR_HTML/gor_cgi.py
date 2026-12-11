#!/usr/bin/biopython

import mycgi
import subprocess
import tempfile
import os
import mysql.connector
import base64

print("Content-type:text/html\n\n")

nav = """
<!DOCTYPE html>
<html>
    <head>
        <meta charset="utf-8">
        <title>GOR Prediction Results</title>
        <link rel="stylesheet" href="main.css">
    </head>
    <body>
        <nav class = "navigation">
            <ul>
                <li style="align-self: left;"><a href="GOR_predict.html">Zur&uuml;ck</a></li>
            </ul>
        </nav>
    </body>
</html>"""

print(nav)
temp_fasta_path = None
prd_file_path = None
temp_input_seclib_path = None
temp_aln_dir_path = None
temp_aln_file_paths = list()
val_file_path = None
sum_file_path = None
plot_file_path = None
temp_training_seclib_path = None
temp_model_path = None

form = mycgi.Form()

predict_args = ['java', '-jar', 'predict.jar', '--model']
                
training_model = form.getvalue('training-model', 'cb513')
training_seclib_model = form.getvalue('seclib_training_file', None)
gor_method = form.getvalue('gor_method', 'gor1')

if not training_seclib_model:
    if 'gor5' in gor_method:
        model_path = f'model_files/{gor_method[4:]}_{training_model}_model.txt'
    else:
        model_path = f'model_files/{gor_method}_{training_model}_model.txt'
    predict_args.append(model_path)
else:
    with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.seclib') as temp_training_seclib:
        temp_training_seclib.write(training_seclib_model)
        temp_training_seclib_path = temp_training_seclib.name

    temp_model_path = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.txt').name

    if 'gor5' in gor_method:
        train_args = ['java', '-jar', 'train.jar', '--db', temp_training_seclib_path, '--method', gor_method[4:], '--model', temp_model_path]
    else:
        train_args = ['java', '-jar', 'train.jar', '--db', temp_training_seclib_path, '--method', gor_method, '--model', temp_model_path]
    predict_args.append(temp_model_path)

    subprocess.call(train_args)

perform_validation = 'validation-checkbox' in form
display_confidences = 'confidences-checkbox' in form
perform_postprocessing = 'postprocessing-checkbox' in form

if perform_postprocessing:
    predict_args.append('--postprocessing')
if display_confidences:
    predict_args.append('--probabilities')
predict_args.append('--format')
if perform_validation:
    predict_args.append('txt')
else:
    predict_args.append('html')

db_type = form.getvalue('db_type', 'pdb')
input_method = form.getvalue('input_method', 'none')
manual_ids = form.getvalue('manual_ids', None)
fasta = form.getvalue('fasta_input', None)
if 'aln_dir' in form:
    aln_list = form['aln_dir']
else:
    aln_list = None

if input_method == 'text' and manual_ids != None:
    with tempfile.NamedTemporaryFile(mode='w', suffix=".seclib", delete=False) as temp_input_seclib:
        temp_input_seclib_path = temp_input_seclib.name
        id_list = manual_ids.split(', ')
        if db_type == 'pdb':
            seclib_args = ['python3', 'python_scripts/seclib_from_pdb.py', '--output', temp_input_seclib_path, '--id']
        elif db_type == 'uniprot':
            seclib_args = ['python3', 'python_scripts/seclib_from_uniprot.py', '--output', temp_input_seclib_path, '--id']
        elif db_type == 'own_db':
            seclib_args = ['python3', 'python_scripts/seclib_from_db.py', '--output', temp_input_seclib_path, '--id']
        else: 
            seclib_args = None
    if seclib_args is not None:
        seclib_args.extend(id_list)
        subprocess.call(seclib_args)
        predict_args.extend(['--seq', ' ', '--for-validation', temp_input_seclib_path])
    else:
        print('<p>Fehler: Unbekannter Datenbanktyp.</p>')

elif input_method == 'fasta' and fasta != None:
    with tempfile.NamedTemporaryFile(mode='wb', suffix=".fasta", delete=False) as temp_fasta:
        temp_fasta.write(fasta)
        temp_fasta_path = temp_fasta.name

    predict_args.extend(['--seq', temp_fasta_path])

elif input_method == 'aln' and aln_list != None:
    if not isinstance(aln_list, list):
        aln_content_list = [aln_list]

    with tempfile.TemporaryDirectory(suffix='aln', delete=False) as temp_aln_dir:
        temp_aln_file_paths = list()
        for aln_file in aln_list:
            curr_aln_file_path = os.path.join(temp_aln_dir, os.path.basename(aln_file.filename))
            with open(curr_aln_file_path, 'wb') as curr_aln_file:
                curr_aln_file.write(aln_file.file.read())
                temp_aln_file_paths.append(curr_aln_file_path)
        temp_aln_dir_path = temp_aln_dir
        predict_args.extend(['--maf', temp_aln_dir])

with tempfile.NamedTemporaryFile(mode='w', suffix='.prd', delete=False) as prd_out:
    subprocess.call(predict_args, stdout=prd_out)    
    prd_file_path = prd_out.name

if perform_validation and input_method != 'fasta':
    plot_file_path = 'tmp_plot.png' #tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.sum').name
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.sum') as sum_file: 
        sum_file_path = sum_file.name
        validation_args = ['java', '-jar', 'validateGor.jar', '-p', prd_file_path, '-r', temp_input_seclib_path, '-s', sum_file_path , '-d', ' ', '-f', 'html']
    try:
        val_output = subprocess.check_output(validation_args).decode('utf-8')
    except subprocess.CalledProcessError:
        val_output = ''
    subprocess.call(['python3', 'python_scripts/plot_val_summary.py', '--sum', sum_file_path, '--out-plot', plot_file_path])

    if val_output:
        parts = val_output.split('Fügen sie hier den Plot ein')
        if len(parts) == 2:
            print(parts[0])
            with open(plot_file_path, 'rb') as plot_file:
                encoded_string = base64.b64encode(plot_file.read()).decode('utf-8')

            print(f'<img src="data:image/png;base64,{encoded_string}" style="display: block; margin: 0 auto; width: 60%; border: 5px solid #013328; border-radius: 15px;">')
            print(parts[1])
        else:
            print(val_output)

else:
    with open(prd_file_path, 'r') as in_file:
        for line in in_file:
            print(line)

if temp_fasta_path:
    os.remove(temp_fasta_path)
if prd_file_path:
    os.remove(prd_file_path)
if temp_input_seclib_path:
    os.remove(temp_input_seclib_path)
if temp_aln_dir_path:
    for path in temp_aln_file_paths:
        os.remove(path)
    os.rmdir(temp_aln_dir_path)
if val_file_path:
    os.remove(val_file_path)
if sum_file_path:
    os.remove(sum_file_path)
if plot_file_path:
    os.remove(plot_file_path)
if temp_training_seclib_path:
    os.remove(temp_training_seclib_path)
if temp_model_path:
    os.remove(temp_model_path)