#!/usr/bin/env bash
# Downloads the two voice models of narrate.py (about 2.2 GB) to a folder and checks them:
#   lectures/pipeline/narrator-models.sh lectures/build
# Kokoro-82M (Apache-2.0) and the speech encoder and decoder of Chatterbox Turbo (MIT).
set -euo pipefail
to=${1:?folder}
hf() {   # repository revision file target
  mkdir -p "$(dirname "$to/$4")"
  [ -f "$to/$4" ] || curl -sSfL --retry 5 --retry-all-errors "https://huggingface.co/$1/resolve/$2/$3" -o "$to/$4"
}
k=(onnx-community/Kokoro-82M-v1.0-ONNX 1939ad2a8e416c0acfeecc08a694d14ef25f2231)
c=(ResembleAI/chatterbox-turbo-ONNX d21799bd0354adb85e348b8a0442a8405110a2cf)
hf "${k[@]}" onnx/model.onnx kokoro/model.onnx
hf "${k[@]}" voices/am_michael.bin kokoro/am_michael.bin
for f in speech_encoder conditional_decoder; do
  hf "${c[@]}" onnx/$f.onnx chatterbox/onnx/$f.onnx
  hf "${c[@]}" onnx/$f.onnx_data chatterbox/onnx/$f.onnx_data
done
(cd "$to" && sha256sum -c --quiet) <<'SUMS'
8fbea51ea711f2af382e88c833d9e288c6dc82ce5e98421ea61c058ce21a34cb  kokoro/model.onnx
1d1f21dd8da39c30705cd4c75d039d265e9bc4a2a93ed09bc9e1b1225eb95ba1  kokoro/am_michael.bin
4d66128037517dd51d370edc9b89ce36d42c75dcbd96e7216c7fb45dfae36045  chatterbox/onnx/speech_encoder.onnx
c9915ff6c529e7bb80983b525255e6744d6c39c7e35b12720925ba99ed0d0a2f  chatterbox/onnx/speech_encoder.onnx_data
8c43f3a1d0ddb1a86e226a244d7cda5396c67f5c6412789c23900c646e3ffc50  chatterbox/onnx/conditional_decoder.onnx
05f162a519f3e9abaf0b7337ae037f4af8b2b30c4455d39b2c61ed3a9b2b5476  chatterbox/onnx/conditional_decoder.onnx_data
SUMS
python3 - "$to/kokoro" <<'PY'
import sys
import numpy as np
d = sys.argv[1]
np.savez(f"{d}/voices.npz", am_michael=np.fromfile(f"{d}/am_michael.bin", np.float32).reshape(-1, 1, 256))
PY
