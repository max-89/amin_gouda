#!/usr/bin/env bash
set -euo pipefail
export HOME=/home/aminx/.colab_acc3
COLAB=/home/aminx/.local/bin/colab
CFG=/home/aminx/.colab_acc3/.config/colab-cli/ijfm_v5_sessions.json

timeout 60 "$COLAB" --config "$CFG" exec -s ijfm_v5 << 'PYEOF' 2>&1 | grep -v -i keyring
import glob, json, os, pathlib, shutil, signal, subprocess, time

dry_json = pathlib.Path("/content/ijfm_v5/dry/phase1_v3_results.json")
dry_oof = pathlib.Path("/content/ijfm_v5/dry/oof")
assert dry_json.exists(), "Missing dry phase1_v3_results.json"
oofs = sorted(dry_oof.glob("oof_*.csv"))
print("DRY_OOF_COUNT:", len(oofs))
for req in ["oof_Tier2B_LGO.csv", "oof_Tier2B_LOSO20.csv", "oof_Tier2B_NoThermFac_LGO.csv"]:
    assert (dry_oof / req).exists(), f"Missing {req}"

# Stop duplicate recompute wrapper cleanly
subprocess.run(["pkill", "-f", "run_v5_all.sh"], check=False)
subprocess.run(["pkill", "-f", "run_phase1_v5.py"], check=False)
time.sleep(2)

# Copy dry OOFs into results_v5/oof
dst_oof = pathlib.Path("/content/ijfm_v5/results_v5/oof")
dst_oof.mkdir(parents=True, exist_ok=True)
for src in oofs:
    shutil.copy2(src, dst_oof / src.name)
print("COPIED_OOFS:", len(list(dst_oof.glob("oof_*.csv"))))

sh = """#!/usr/bin/env bash
set -euo pipefail
trap 'echo FAILED > /content/V5_FAIL' ERR
rm -f /content/V5_DONE /content/V5_FAIL
cd /content/ijfm_v5

echo "=== STAGE 2 (RESUMED FROM DRY OOF): n-perm 200, n-boot 10000 ==="
python3 -u run_phase1_v5.py --data-dir /content/ijfm_v5/data --overrides-csv /content/ijfm_v5/data/v5_label_overrides.csv --out-dir /content/ijfm_v5/results_v5 --n-perm 200 --n-boot 10000 --resume-from-oof
grep -q "VERDICT PASS" /content/run_v5_stage2.log

echo "=== STAGE 3: 1000 recipe-matched conditional permutations (Side A v5) ==="
python3 -u run_side_a_v5.py --data-dir /content/ijfm_v5/data --overrides-csv /content/ijfm_v5/data/v5_label_overrides.csv --out-dir /content/ijfm_v5/results_v5 --n-perm 1000

tar -czf /content/ijfm_v5/results_v5_bundle.tar.gz -C /content/ijfm_v5 results_v5
touch /content/V5_DONE
echo "=== ALL_STAGES_DONE ==="
"""
pathlib.Path("/content/run_v5_fast_finish.sh").write_text(sh, encoding="utf-8", newline="\n")
os.chmod("/content/run_v5_fast_finish.sh", 0o755)
logf = open("/content/run_v5_stage2.log", "w")
p = subprocess.Popen(
    ["nohup", "bash", "/content/run_v5_fast_finish.sh"],
    stdout=logf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True,
)
print("FAST_STAGE2_PID:", p.pid)
PYEOF
