#!/usr/bin/env bash

set -e

cd "$(dirname $(readlink -f $0))/.."

docker-compose build --build-arg USER_ID=$(id -u) --build-arg GROUP_ID=$(id -g)
docker-compose up -d
