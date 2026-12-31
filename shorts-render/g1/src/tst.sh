# tst.sh 편 폭 샘플 폴더 장번호... : 4개씩 동시에
ep=$1 w=$2 s=$3 d=$4; shift 4; rm -rf $d; i=0; for g in 0 1 2 3; do L=""; j=0; for f in "$@"; do [ $((j%4)) = $g ] && L="$L $f"; j=$((j+1)); done; [ -n "$L" ] && (LIST="$L" timeout 70 ../short6/venv/bin/python pkg/films.py $ep 0 1 1 $w $s $PWD/$d 2>&1 | grep -E 'Error|line |FRAME' | grep -v WARN)& done; wait
ffmpeg -v error -y -pattern_type glob -i "$d/f_*.png" -vf "scale=320:-1,tile=$(ls $d | wc -l)x1" -frames:v 1 chk/$d.png
