#!/usr/bin/env bash

pip install -e .

kadi assets dev
kadi db init
kadi i18n compile

while [[ -z "$(curl -sf http://elasticsearch:9200/_cluster/health)" ]]; do
  sleep 1
done

kadi search init

flask run --host=0.0.0.0
