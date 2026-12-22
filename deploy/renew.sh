#!/bin/bash
set -euo pipefail
live=/etc/letsencrypt/live/pytorch.xallor.com
[[ ${RENEWED_LINEAGE:-} == "$live" ]] || exit 0
cd /etc/pytorch-docs
gw=$(docker ps -q --filter label=com.docker.compose.project=xallor-api --filter label=com.docker.compose.service=gateway)
[[ $gw =~ ^[0-9a-f]+$ ]]
install -m 644 "$live/fullchain.pem" tls/fullchain.pem
install -m 600 "$live/privkey.pem" tls/privkey.pem

# The original gateway predates the read-only Compose mounts. It can adopt
# this vhost without being recreated; later gateway containers use the mounts.
if ! docker inspect -f '{{range .Mounts}}{{println .Destination}}{{end}}' "$gw" | grep -qx /etc/nginx/pytorch; then
    docker exec "$gw" mkdir -p /etc/nginx/pytorch
    docker cp tls/. "$gw:/etc/nginx/pytorch/"
    docker cp gateway.conf "$gw:/etc/nginx/conf.d/pytorch.conf"
fi
docker exec "$gw" nginx -t
docker exec "$gw" nginx -s reload
