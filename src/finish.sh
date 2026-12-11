#!/bin/bash
# Wait for training to exit, then export to ONNX and evaluate on the held-out test set.
cd /home/user/nigahban
export HF_HUB_DISABLE_XET=1 OMP_NUM_THREADS=4 PYTHONUNBUFFERED=1
while pgrep -f "[t]rain.py" > /dev/null; do sleep 60; done
echo "=== training finished $(date) ==="
tail -3 reports/train.log
echo "=== export ==="
python3 -I src/export_onnx.py 2>&1 | grep -viE "warn|futur|torch.onnx"
echo "=== evaluate ==="
python3 -I src/evaluate.py 2>&1 | grep -viE "warn|futur"
echo "=== done $(date) ==="
