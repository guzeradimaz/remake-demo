#!/usr/bin/env bash
# Deploys public/ to https://guzerchuk.site/demo/remake/
exec "$(dirname "$0")/../deploy.sh" remake "$@"
