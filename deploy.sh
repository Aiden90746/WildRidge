#!/bin/bash
# Publish Wild Ridge to https://wildridge.187-127-97-72.sslip.io   Usage: ./deploy.sh      (undo: ./deploy.sh rollback)
# First time only: ssh -i ~/.ssh/hostinger_gamecenter root@187.127.97.72 gamecenter site wildridge wild-ridge
# HARD RULE: never touch ALICE on this server. Only this script, gamecenter commands and read-only checks.
set -e
cd "$(dirname "$0")"
KEY=~/.ssh/hostinger_gamecenter; H=root@187.127.97.72
NAME=wildridge; DIR=/var/www/wild-ridge; TITLE="Wild Ridge"
URL=https://$NAME.187-127-97-72.sslip.io/
if [ "$1" = rollback ]; then
  ssh -i $KEY $H "test -d $DIR.old && rm -rf $DIR.bad && mv $DIR $DIR.bad && mv $DIR.old $DIR"; echo "Rolled back: $URL"; exit
fi
FILES="index.html manifest.json icon-180.png icon-192.png icon-512.png card.jpg"
ssh -i $KEY $H "rm -rf $DIR.new && mkdir -p $DIR.new"
scp -q -r -i $KEY $FILES assets $H:$DIR.new/
ssh -i $KEY $H "find $DIR.new -type d -exec chmod 755 {} + && find $DIR.new -type f -exec chmod 644 {} + && rm -rf $DIR.old && (test -d $DIR && mv $DIR $DIR.old || true) && mv $DIR.new $DIR"
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  if curl -fsS "$URL" 2>/dev/null | grep -q "<title>$TITLE</title>"; then echo "Deployed: $URL"; exit 0; fi; sleep 5
done
echo "Live check failed: $URL"; exit 1
