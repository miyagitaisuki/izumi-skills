D=../../lessons/minna-32/thu-dien-anh
bunx remotion bundle $D/src/index.tsx --public-dir $D/public --out-dir $D/goi 2>&1 | grep -i error
bunx remotion render $D/goi DienAnh $D/dien-anh-tho.mp4 --gl angle --concurrency 4 --crf 17 --log error 2>&1 | tail
ffmpeg -v error -y -i $D/dien-anh-tho.mp4 -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k $D/dien-anh.mp4
ffmpeg -v error -y -i $D/dien-anh.mp4 -vf "select='eq(n\,110)+eq(n\,225)+eq(n\,272)+eq(n\,300)+eq(n\,390)+eq(n\,470)+eq(n\,522)+eq(n\,630)',scale=960:-1,tile=2x4" -frames:v 1 -q:v 3 $D/soi-phim.jpg
