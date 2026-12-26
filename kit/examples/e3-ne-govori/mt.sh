for a in 0 517 1034 1551; do python3 matte.py $a $((a+517)) > mt$a.log 2>&1 & done; wait; echo МАСКА > mt.done
