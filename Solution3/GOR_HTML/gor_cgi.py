#!/usr/bin/env python3

import base64
import os
import re
import subprocess
import sys
import tempfile

try:  # the teaching server provides this module
    import mycgi
except Exception:  # missing, or written for a newer Python than this one
    import local_form as mycgi

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
JARS = os.path.join(REPO, "Solution3", "finaljars")
CONVERTERS = os.path.join(
    REPO, "Solution3", "GOR", "python_scripts", "seclib_converters"
)


def jar(name):
    """Absolute path to a built jar, so the script runs from any directory."""
    local = os.path.join(HERE, name)
    return local if os.path.exists(local) else os.path.join(JARS, name)


def converter(name):
    local = os.path.join(HERE, name)
    return local if os.path.exists(local) else os.path.join(CONVERTERS, name)


SECLIB_SCRIPTS = {
    'pdb': 'seclib_from_pdb.py',
    'uniprot': 'seclib_from_uniprot.py',
    'own_db': 'seclib_from_db.py',
}


def rename_prediction_ids(prediction_path, reference_path):
    """Give the prediction records the identifiers the reference uses.

    seclib_from_pdb.py names a record after the PDB header and the chain, so
    ">154L_A". A prediction over an alignment directory names its records
    after the files, so ">154l". The validator matches on the identifier, so
    the two sets would never intersect.

    Renaming the prediction rather than the reference also keeps the PDB form,
    which the validator needs to offer its 3D structure view.

    Returns the number of records that could be matched.
    """
    with open(reference_path) as handle:
        reference_ids = [line[1:].strip() for line in handle
                         if line.startswith('>')]

    by_code = {}
    for reference_id in reference_ids:
        by_code.setdefault(reference_id.split('_')[0].lower(), reference_id)

    with open(prediction_path) as handle:
        text = handle.read()

    matched = 0
    lines = []
    for line in text.splitlines():
        if line.startswith('>'):
            code = line[1:].strip().split('_')[0].lower()
            if code in by_code:
                line = '>' + by_code[code]
                matched += 1
        lines.append(line)

    if matched:
        with open(prediction_path, 'w') as handle:
            handle.write('\n'.join(lines) + '\n')
    return matched


def build_reference_seclib(id_list, db_type):
    """Fetch reference structures for the given IDs.

    Returns the path to a .seclib file, or None if the lookup failed. The
    validator needs this file; without it validation cannot run.
    """
    script = SECLIB_SCRIPTS.get(db_type)
    if script is None or not id_list:
        return None

    with tempfile.NamedTemporaryFile(mode='w', suffix='.seclib', delete=False) as handle:
        output_path = handle.name

    command = [sys.executable, converter(script), '--output', output_path, '--id']
    command.extend(id_list)

    if subprocess.call(command) != 0 or os.path.getsize(output_path) == 0:
        os.remove(output_path)
        return None
    return output_path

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

predict_args = ['java', '-jar', jar('predict.jar'), '--model']
                
training_model = form.getvalue('training-model', 'cb513')
training_seclib_model = form.getvalue('seclib_training_file', None)
gor_method = form.getvalue('gor_method', 'gor1')

if not training_seclib_model:
    if 'gor5' in gor_method:
        model_path = os.path.join(HERE, 'model_files', f'{gor_method[4:]}_{training_model}_model.txt')
    else:
        model_path = os.path.join(HERE, 'model_files', f'{gor_method}_{training_model}_model.txt')
    predict_args.append(model_path)
else:
    with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.seclib') as temp_training_seclib:
        temp_training_seclib.write(training_seclib_model)
        temp_training_seclib_path = temp_training_seclib.name

    temp_model_path = tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.txt').name

    if 'gor5' in gor_method:
        train_args = ['java', '-jar', jar('train.jar'), '--db', temp_training_seclib_path, '--method', gor_method[4:], '--model', temp_model_path]
    else:
        train_args = ['java', '-jar', jar('train.jar'), '--db', temp_training_seclib_path, '--method', gor_method, '--model', temp_model_path]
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
            seclib_args = [sys.executable, converter('seclib_from_pdb.py'), '--output', temp_input_seclib_path, '--id']
        elif db_type == 'uniprot':
            seclib_args = [sys.executable, converter('seclib_from_uniprot.py'), '--output', temp_input_seclib_path, '--id']
        elif db_type == 'own_db':
            seclib_args = [sys.executable, converter('seclib_from_db.py'), '--output', temp_input_seclib_path, '--id']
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
    temp_aln_dir = tempfile.mkdtemp(suffix='aln')
    temp_aln_file_paths = list()
    for aln_file in aln_list:
        curr_aln_file_path = os.path.join(temp_aln_dir, os.path.basename(aln_file.filename))
        with open(curr_aln_file_path, 'wb') as curr_aln_file:
            curr_aln_file.write(aln_file.file.read())
            temp_aln_file_paths.append(curr_aln_file_path)
    temp_aln_dir_path = temp_aln_dir
    predict_args.extend(['--maf', temp_aln_dir])

    if perform_validation:
        # Alignment input carries no reference structures, so look them up
        # from the alignment file names before validating.
        aln_ids = [
            os.path.splitext(os.path.basename(path))[0]
            for path in temp_aln_file_paths
        ]
        temp_input_seclib_path = build_reference_seclib(aln_ids, db_type)

with tempfile.NamedTemporaryFile(mode='w', suffix='.prd', delete=False) as prd_out:
    subprocess.call(predict_args, stdout=prd_out)    
    prd_file_path = prd_out.name

def show_prediction():
    """Print the raw prediction, used whenever validation cannot run."""
    with open(prd_file_path, 'r') as in_file:
        for line in in_file:
            print(line)


if (input_method == 'aln' and perform_validation and temp_input_seclib_path
        and not rename_prediction_ids(prd_file_path, temp_input_seclib_path)):
    os.remove(temp_input_seclib_path)
    temp_input_seclib_path = None

if perform_validation and input_method != 'fasta' and temp_input_seclib_path:
    with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.png') as plot_handle:
        plot_file_path = plot_handle.name
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.sum') as sum_file:
        sum_file_path = sum_file.name
    # Without a fixed locale the JVM writes "53,3" on a German system, which
    # the plotting script cannot parse.
    validation_args = ['java', '-Duser.language=en', '-Duser.country=US',
                       '-jar', jar('validateGor.jar'), '-p', prd_file_path, '-r', temp_input_seclib_path, '-s', sum_file_path , '-d', ' ', '-f', 'html']

    try:
        val_output = subprocess.check_output(validation_args, stderr=subprocess.STDOUT).decode('utf-8')
    except subprocess.CalledProcessError as error:
        val_output = ''
        print('<p>Die Validierung ist fehlgeschlagen. Die Vorhersage steht unten.</p>')
        print(f'<pre>{error.output.decode("utf-8", "replace")[-2000:]}</pre>')
    except FileNotFoundError:
        val_output = ''
        print('<p>validateGor.jar wurde nicht gefunden. Bitte zuerst ./build.sh ausf&uuml;hren.</p>')

    if val_output:
        plot_result = subprocess.run(
            [sys.executable,
             os.path.join(REPO, 'Solution3', 'GOR', 'python_scripts',
                          'plotting_scripts', 'plot_val_summary.py'),
             '--sum', sum_file_path, '--out-plot', plot_file_path],
            capture_output=True)

        # The validator writes "F\u00fcgen sie hier den Plot ein". Depending on
        # the JVM's output encoding the umlaut arrives as itself, as "?" or
        # HTML-escaped, so match it loosely.
        parts = re.split(r'F(?:\u00fc|&uuml;|.)gen sie hier den Plot ein',
                         val_output, maxsplit=1)
        if len(parts) == 2:
            print(parts[0])
            # NamedTemporaryFile leaves an empty file behind, so size decides
            # whether the plot was actually written.
            if os.path.getsize(plot_file_path) > 0:
                with open(plot_file_path, 'rb') as plot_file:
                    encoded_string = base64.b64encode(plot_file.read()).decode('utf-8')

                print(f'<img src="data:image/png;base64,{encoded_string}" style="display: block; margin: 0 auto; width: 60%; border: 5px solid #013328; border-radius: 15px;">')
            else:
                print('<p>Das Zusammenfassungsdiagramm konnte nicht erzeugt '
                      'werden.</p>')
                detail = plot_result.stderr.decode('utf-8', 'replace').strip()
                if detail:
                    print(f'<pre>{detail[-1500:]}</pre>')
            print(parts[1])
        elif 'Exception' in val_output:
            print('<p>Die Validierung konnte keine Statistik berechnen. '
                  'Die Vorhersage steht unten.</p>')
            show_prediction()
        else:
            print(val_output)
    else:
        show_prediction()

else:
    if perform_validation and input_method != 'fasta':
        print('<p>Keine Referenzstrukturen gefunden, daher ohne Validierung. '
              'Die Vorhersage steht unten.</p>')
    show_prediction()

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
if plot_file_path and os.path.exists(plot_file_path):
    os.remove(plot_file_path)
if temp_training_seclib_path:
    os.remove(temp_training_seclib_path)
if temp_model_path:
    os.remove(temp_model_path)