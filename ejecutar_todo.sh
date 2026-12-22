#!/bin/bash
set -euo pipefail

# Elegir numero
num=2000
if test $# -ge 1; then
    num="$1"
fi


make > /dev/null
python descargar-dataset.py

echo 'Ejecutando algoritmo BFS sobre dataset...'
./shortest_path -r $num > out_bfs
echo 'Ejecutando algoritmo de Dijkstra sobre dataset...'
./shortest_path -r $num -d > out_dij

python analizar.py out_bfs
echo ' '
python analizar.py out_bfs out_dij