#!/usr/bin/env bash
pip install -e .

kadi assets dev
kadi db init
kadi i18n compile

kadi run --host=0.0.0.0
