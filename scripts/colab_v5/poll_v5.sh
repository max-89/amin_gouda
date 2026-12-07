#!/usr/bin/env bash
export HOME=/home/aminx/.colab_acc3
COLAB=/home/aminx/.local/bin/colab
CFG=/home/aminx/.colab_acc3/.config/colab-cli/ijfm_v5_sessions.json

timeout 45 "$COLAB" --config "$CFG" exec -s ijfm_v5 << 'PYEOF' 2>&1 | grep -v -i keyring
import os, subprocess
print("DONE:", os.path.exists("/content/V5_DONE"), "| FAIL:", os.path.exists("/content/V5_FAIL"))
print("PS:", subprocess.getoutput("ps -eo pid,pcpu,etime,args | grep -E 'run_phase1_v5|run_side_a_v5|run_v5_' | grep -v grep"))
for p in ["/content/run_v5_stage2.log", "/content/run_v5.log"]:
    if os.path.exists(p):
        txt = open(p).read()
        print(f"=== {p} TAIL ===")
        print(txt[-2200:])
        break
PYEOF
