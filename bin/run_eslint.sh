#!/usr/bin/env bash
set -e

# Workaround to ensure that packages can be imported correctly when running in the CI.
if [[ -n $GITLAB_CI && ! -e ./node_modules ]]; then
  ln -s $NODE_PATH .
fi

npm run --silent eslint "$@" --fix --max-warnings=0
