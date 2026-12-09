#!/bin/sh
# Rebuild site/data.json and site/words-0..3.json.gz from the source texts. Needs Python 3.9+ and nothing else. About 1 minute.
set -e
cd "$(dirname "$0")"
echo "1/4  reading the Hebrew text"
python3 -I pipeline/parse.py sources/tanakh pipeline/verses.json
echo "2/4  reading the clause tags"
python3 -I pipeline/bhsa.py > /dev/null
echo "3/4  matching each name to its clause"
python3 -I pipeline/align.py > /dev/null
echo "4/4  assembling the explorer's data"
python3 -I pipeline/build.py pipeline/verses.json sources/lex/HebrewStrong.xml site/data.json
echo "done: site/data.json + site/words-0..3.json.gz"
