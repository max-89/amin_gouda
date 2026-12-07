#!/usr/bin/env bash
set -euo pipefail
export HOME=/home/aminx/.colab_acc3
COLAB=/home/aminx/.local/bin/colab
CFG=/home/aminx/.colab_acc3/.config/colab-cli/ijfm_v5_sessions.json
mkdir -p "$(dirname "$CFG")"

echo "=== 1. Existing sessions ==="
"$COLAB" --config "$CFG" sessions < /dev/null 2>&1 | grep -v -i keyring || true

echo "=== 2. Provision ijfm_v5 ==="
if ! timeout 180 "$COLAB" --config "$CFG" new -s ijfm_v5 --high-mem < /dev/null 2>&1 | grep -v -i keyring; then
  echo "High-mem fallback -> standard CPU"
  timeout 180 "$COLAB" --config "$CFG" new -s ijfm_v5 < /dev/null 2>&1 | grep -v -i keyring
fi

echo "=== 3. Check VM specs & packages ==="
"$COLAB" --config "$CFG" exec -s ijfm_v5 << 'PYEOF' 2>&1 | grep -v -i keyring
import os, sys, subprocess
os.makedirs("/content/ijfm_v5", exist_ok=True)
print("PY:", sys.version.split()[0], "| CPUS:", os.cpu_count())
print(subprocess.getoutput("free -g | head -2"))
missing = []
for pkg in ["sklearn", "scipy", "pandas", "numpy", "joblib", "xgboost", "lightgbm", "shap"]:
    try:
        __import__(pkg)
    except Exception:
        missing.append("scikit-learn" if pkg == "sklearn" else pkg)
if missing:
    print("Installing:", missing)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *missing])
print("PKGS_READY")
PYEOF

echo "=== 4. Upload v5_bundle.tar.gz ==="
"$COLAB" --config "$CFG" upload -s ijfm_v5 /mnt/h/Amin_gouda/v5_expanded/v5_bundle.tar.gz /content/ijfm_v5/v5_bundle.tar.gz < /dev/null 2>&1 | grep -v -i keyring | tail -n 5

echo "=== 5. Extract & Launch detached pipeline ==="
"$COLAB" --config "$CFG" exec -s ijfm_v5 << 'PYEOF' 2>&1 | grep -v -i keyring
import os, pathlib, subprocess, tarfile

work = pathlib.Path("/content/ijfm_v5")
with tarfile.open(work / "v5_bundle.tar.gz", "r:gz") as tf:
    tf.extractall(work)

sh = """#!/usr/bin/env bash
set -euo pipefail
trap 'echo FAILED > /content/V5_FAIL' ERR
rm -f /content/V5_DONE /content/V5_FAIL
cd /content/ijfm_v5

echo "=== STAGE 1: dry run gate (n-perm 5, n-boot 50) ==="
python3 -u run_phase1_v5.py --data-dir /content/ijfm_v5/data --overrides-csv /content/ijfm_v5/data/v5_label_overrides.csv --out-dir /content/ijfm_v5/dry --n-perm 5 --n-boot 50
grep -q "VERDICT PASS" /content/run_v5.log

echo "=== STAGE 2: full v5 Phase 1 benchmark (n-perm 200, n-boot 10000) ==="
python3 -u run_phase1_v5.py --data-dir /content/ijfm_v5/data --overrides-csv /content/ijfm_v5/data/v5_label_overrides.csv --out-dir /content/ijfm_v5/results_v5 --n-perm 200 --n-boot 10000

echo "=== STAGE 3: 1000 recipe-matched conditional permutations (Side A v5) ==="
python3 -u run_side_a_v5.py --data-dir /content/ijfm_v5/data --overrides-csv /content/ijfm_v5/data/v5_label_overrides.csv --out-dir /content/ijfm_v5/results_v5 --n-perm 1000

tar -czf /content/ijfm_v5/results_v5_bundle.tar.gz -C /content/ijfm_v5 results_v5
touch /content/V5_DONE
echo "=== ALL_STAGES_DONE ==="
"""
pathlib.Path("/content/run_v5_all.sh").write_text(sh, encoding="utf-8", newline="\n")
os.chmod("/content/run_v5_all.sh", 0o755)
logf = open("/content/run_v5.log", "w")
p = subprocess.Popen(
    ["nohup", "bash", "/content/run_v5_all.sh"],
    stdout=logf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True,
)
print("LAUNCHED_PID:", p.pid, "| files:", sorted(os.listdir(work)))
PYEOF
