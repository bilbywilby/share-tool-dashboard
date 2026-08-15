#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard

STEPS=(
    "./init-package-json.sh"
    "./install-deps.sh"
    "./setup-backend.sh"
    "./setup-docker.sh"
    "./ci-fix.sh"
    "./verify-build.sh"
)

for script in "${STEPS[@]}"; do
    if [ -f "$script" ]; then
        "$script"
    fi
done
