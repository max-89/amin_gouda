#!/usr/bin/env bash
set -euo pipefail
export HOME=/home/aminx/.colab_acc3
COLAB=/home/aminx/.local/bin/colab
CFG=/home/aminx/.colab_acc3/.config/colab-cli/ijfm_v5_sessions.json
OUT_DIR=/mnt/h/Amin_gouda/results_v5
mkdir -p "$OUT_DIR"

echo "=== Downloading results_v5_bundle.tar.gz and logs ==="
timeout 120 "$COLAB" --config "$CFG" download -s ijfm_v5 /content/ijfm_v5/results_v5_bundle.tar.gz "$OUT_DIR/results_v5_bundle.tar.gz" < /dev/null 2>&1 | grep -v -i keyring | tail -n 5
timeout 60 "$COLAB" --config "$CFG" download -s ijfm_v5 /content/run_v5.log "$OUT_DIR/run_v5.log" < /dev/null 2>&1 | grep -v -i keyring | tail -n 5 || true
timeout 60 "$COLAB" --config "$CFG" download -s ijfm_v5 /content/run_v5_stage2.log "$OUT_DIR/run_v5_stage2.log" < /dev/null 2>&1 | grep -v -i keyring | tail -n 5 || true
tar -xzf "$OUT_DIR/results_v5_bundle.tar.gz" -C /mnt/h/Amin_gouda/

echo "=== Stopping Colab VM ijfm_v5 ==="
timeout 120 "$COLAB" --config "$CFG" stop -s ijfm_v5 < /dev/null 2>&1 | grep -v -i keyring || true
echo "=== Verifying 0 active sessions & usage ==="
"$COLAB" --config "$CFG" sessions < /dev/null 2>&1 | grep -v -i keyring || true
"$COLAB" --config "$CFG" usage < /dev/null 2>&1 | grep -v -i keyring || true
