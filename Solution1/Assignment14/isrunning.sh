#!/bin/bash
var_process=$1;
var_uname=$2;

#ps -u $var_uname -a -x | grep $var_process
#var_entries = $(ps aux | awk -v u="$var_uname" -v p="$var_process" '$1 == u && $11 == p {print}' | wc -l)
pgrep -u $var_uname $var_process

exit $((! $?))