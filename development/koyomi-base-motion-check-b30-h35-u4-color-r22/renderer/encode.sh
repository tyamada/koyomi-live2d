set -eu
for i in 0 1 2; do cp "$Y21/play-$i.mp4" .; done
python3 encode.py 14 10 play-3.mp4
python3 measure.py play-*.mp4 >playback.txt
