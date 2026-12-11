#!/bin/bash
Host=$1   
ssh "$Host" "awk '{printf \"1min: %.2f\n5min: %.2f\n15min: %.2f\n\", \$1, \$2, \$3}' /proc/loadavg"
 

#Backslash vor $ damit die shell wartet

#ohne ssh key bleibt programm hängen.

