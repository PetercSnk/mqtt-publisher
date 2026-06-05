#!/bin/sh

podman run \
    --detach \
    --name publisher \
    --publish 8000:8000/tcp \
    --rm \
    --user $(id -u):$(id -g) \
    --userns keep-id \