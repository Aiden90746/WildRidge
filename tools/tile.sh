#!/bin/bash
# Makes a ground or cloth photo repeat without a visible edge: tools/tile.sh <name> <crop> <size>
cd "$(dirname "$0")/photo-src"
F="$2,scale=${3}:${3},format=gbrp"
ffmpeg -v error -y -i $1.png -i $1.png -filter_complex "[0]${F}[a];[1]${F},scroll=hpos=0.5:vpos=0.5[b];[a][b]blend=all_expr='st(0,max(abs(X/W-.5),abs(Y/H-.5))*2);st(1,clip((ld(0)-.6)/.34,0,1));A*(1-ld(1))+B*ld(1)'" -q:v 3 -frames:v 1 ../../assets/$1.jpg
