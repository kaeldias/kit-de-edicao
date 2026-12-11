#!/usr/bin/env bash
# Mesmo instalador de instalar.sh, com o nome usado no kit de escrita.
# Same installer as instalar.sh, under the name used by the writing kit.
set -euo pipefail
exec bash "$(dirname "$0")/instalar.sh" "$@"
