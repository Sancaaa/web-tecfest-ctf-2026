#!/bin/sh
set -eu

case "$WEB_CHALLENGE_ID:$TCP_CHALLENGE_ID" in
  *[!0-9:]*|:*|*:)
    echo 'Challenge IDs must be positive integers' >&2
    exit 1
    ;;
esac

mkdir -p /var/log/tecart
envsubst '${WEB_CHALLENGE_ID} ${TCP_CHALLENGE_ID}' \
  < /monitor/nginx.conf.template > /etc/nginx/nginx.conf
exec nginx -g 'daemon off;'
