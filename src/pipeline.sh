#!/bin/bash
cd /home/user/nigahban
export HF_HUB_DISABLE_XET=1 OMP_NUM_THREADS=4 PYTHONUNBUFFERED=1
while pgrep -f "[t]rain.py" > /dev/null; do sleep 60; done
echo "=== DR training done $(date) ==="; grep -E "EPOCH|BEST" reports/train.log | tail -4
echo "=== export DR ==="; python3 -I src/export_onnx.py 2>&1 | grep -viE "warn|futur|torch.onnx"
echo "=== train ocular ==="; python3 -I src/train_odir.py 2>&1 | grep -E "EPOCH|BEST|saved|train [0-9]" | tail -25
echo "=== export ocular ==="; python3 -I src/export_odir.py 2>&1 | grep -viE "warn|futur|torch.onnx"
echo "=== finalize ==="; python3 -I src/finalize.py 2>&1 | grep -viE "warn|futur"
echo "=== pick demo eyes ==="; python3 -I src/pick_samples.py 2>&1 | grep -viE "warn|futur"
echo "=== ship to app ==="; python3 -I src/ship.py 2>&1 | grep -viE "warn|futur"
echo "=== ALL DONE $(date) ==="
