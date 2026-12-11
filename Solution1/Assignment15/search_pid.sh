#!/bin/bash

while getopts "h:u:p:o:" opt; do
  case $opt in
    h) host_names="$OPTARG" ;;
    u) user="$OPTARG" ;;
    p) process="$OPTARG" ;;
    o) output="$OPTARG" ;;
  esac
done

while read -r host;
do
    ssh -n -p12 "$host" sh "${REMOTE_ISRUNNING_SCRIPT:?Set REMOTE_ISRUNNING_SCRIPT}" "$process" "$user"
    result=$?
    echo $host
    echo $result
    if [ $result -eq 1 ]; 
    then
        hit=$host
    fi
done < $host_names

enc_url=$(ssh -p12 $hit awk 'NR==3' /tmp/ppurld.out)
dec_url=$(echo $enc_url | tr 'A-Za-z' 'N-ZA-Mn-za-m')

python3 plot_schnittshell.py --url $dec_url --out "$output"