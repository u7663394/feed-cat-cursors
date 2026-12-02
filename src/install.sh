#!/usr/bin/env bash
set -euo pipefail

source_dir="$(cd "$(dirname "$0")" && pwd)/Yell-Cat"
data_dir="${XDG_DATA_HOME:-$HOME/.local/share}"
destination="$data_dir/icons/Yell-Cat"

install -d "$destination/cursors"
install -m 644 "$source_dir/index.theme" "$destination/index.theme"
for cursor in "$source_dir"/cursors/*; do
    install -m 644 "$cursor" "$destination/cursors/"
done
printf 'Installed Feed Cat to %s\n' "$destination"
printf 'Select Feed Cat in your desktop cursor settings.\n'
