#!/bin/sh

podman run \
    --detach \
    --name publisher \
    --publish 8000:8000/tcp \
    mqtt-publisher