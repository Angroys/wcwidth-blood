#!/bin/sh
# Builds wcwidth_blood/_core.dylib from blood/. BLOOD is the Blood 0.0.23 compiler.
set -e
cd "$(dirname "$0")/blood"
export BLOOD_DB="${BLOOD_DB:-$PWD/../db}"
"${BLOOD:-blood}" build . --emit cdylib --emit-header "$BLOOD_DB/wcwidthblood.h" -o ../wcwidth_blood/_core.dylib "$@"
