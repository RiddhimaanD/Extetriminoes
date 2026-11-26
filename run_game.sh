#!/bin/sh
set -eu

project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python_bin=${PYTHON:-python3}
config_file=${1:-game_config.example.json}

cd "$project_dir"
exec "$python_bin" game_view.py "$config_file"
