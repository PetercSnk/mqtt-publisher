#!/bin/sh

docker run \
    --detach \
    --name publisher \
    --publish 8000:8000 \
    mqtt-publisher