#!/data/data/com.termux/files/usr/bin/bash

WORKDIR=$HOME/AntiVavilon

echo "= RESTARTING ANTIVAVILON STACK ="
$WORKDIR/stop.sh
sleep 2
$WORKDIR/start_permanent.sh
