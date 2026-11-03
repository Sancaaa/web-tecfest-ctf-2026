#!/bin/sh
# Tidak perlu diubah: isi variabel melalui .env. Simpan file ini dengan line ending LF.
set -eu
case "$WEB_CHALLENGE_ID:$TCP_CHALLENGE_ID" in *[!0-9:]*|:*|*:) echo 'Challenge IDs must be positive integers' >&2; exit 1;; esac
mkdir -p /var/log/tecart
# Daftar eksplisit menjaga variabel bawaan Nginx seperti $remote_addr tetap utuh.
envsubst '${WEB_CHALLENGE_ID} ${TCP_CHALLENGE_ID} ${WEB_UPSTREAM} ${TCP_UPSTREAM}' < /monitor/nginx.conf.template > /etc/nginx/nginx.conf
exec nginx -g 'daemon off;'
