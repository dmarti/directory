#! /usr/bin/bash

# Should be run from the top-level directory

# Make a new directory for the current date
DATE=$(date -u +%Y-%m-%d)
TCFDIR="archive/tcfv3/$DATE"
OUTFILE="$TCFDIR/vendor-list.json"
mkdir -p $TCFDIR

if [ -f $OUTFILE ]; then
    echo "$OUTFILE already exists"
    exit 0
fi

exec curl --output $OUTFILE https://vendor-list.consensu.org/v3/vendor-list.json
