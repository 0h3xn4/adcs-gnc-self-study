#!/usr/bin/env bash
# Downloads the voice model of narrate.py (Chatterbox Turbo, MIT, about 4 GB) to a folder and checks it:
#   lectures/pipeline/narrator-models.sh lectures/build
# Needs in the Python environment: torch, safetensors, tokenizers, onnxruntime, kokoro-onnx (for espeak), faster-whisper.
set -euo pipefail
to=${1:?folder}/turbo
mkdir -p "$to"
hf() {   # repository revision file target
  [ -f "$to/$4" ] || curl -sSfL --retry 5 --retry-all-errors "https://huggingface.co/$1/resolve/$2/$3" -o "$to/$4"
}
t=(ResembleAI/chatterbox-turbo 749d1c1a46eb10492095d68fbcf55691ccf137cd)
o=(ResembleAI/chatterbox-turbo-ONNX d21799bd0354adb85e348b8a0442a8405110a2cf)
hf "${t[@]}" t3_turbo_v1.safetensors t3_turbo_v1.safetensors
hf "${t[@]}" s3gen_meanflow.safetensors s3gen_meanflow.safetensors
hf "${o[@]}" tokenizer.json tokenizer.json
hf "${o[@]}" onnx/speech_encoder.onnx speech_encoder.onnx
hf "${o[@]}" onnx/speech_encoder.onnx_data speech_encoder.onnx_data
(cd "$to" && sha256sum -c --quiet) <<'SUMS'
fcf1f8c1d651bb7e3acd69ee5be269b4ac10c02980b7708213d598bc9f7cdf87  t3_turbo_v1.safetensors
d65cb687a2ed581ee6cc297e919ffefa63386944f42364ae13b78a594945514f  s3gen_meanflow.safetensors
3f04e34bea22f9144d1a19151154095bc9ce0430bf421304f5797e716288a906  tokenizer.json
4d66128037517dd51d370edc9b89ce36d42c75dcbd96e7216c7fb45dfae36045  speech_encoder.onnx
c9915ff6c529e7bb80983b525255e6744d6c39c7e35b12720925ba99ed0d0a2f  speech_encoder.onnx_data
SUMS
# The network code of the second part. Only the files are needed, not the packages' own requirements.
python3 -m pip install --quiet --no-deps --target "$to/code" chatterbox-tts==0.1.7 diffusers==0.29.0 conformer==0.3.2 \
  einops==0.8.2 omegaconf==2.4.0 antlr4-python3-runtime==4.9.3 importlib_metadata==10.2.0 zipp==4.1.2
