#!/usr/bin/bash

PIHOST=zea
PROJECT=$(basename $(realpath .))

trap popd EXIT
pushd $PWD
cd $(dirname "$0")

scp pre-receive.sh pi@$PIHOST:$PROJECT
ssh pi@$PIHOST $PROJECT/pre-receive.sh
git push --force pi@$PIHOST:$PROJECT main
ssh pi@$PIHOST "(cd $PROJECT && git checkout main && git reset --hard)"

