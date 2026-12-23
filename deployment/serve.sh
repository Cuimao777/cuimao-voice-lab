#!/usr/bin/env bash
# Start one foreground worker using the active environment. No GPU is chosen automatically.
set -euo pipefail
umask 077
here="$(cd -- "$(dirname -- "$0")" && pwd)"
: "${VOICE_LAB_TOKEN:?Set a private token shared with local probes}"
: "${MODELS:?Set MODELS to the absolute parent of the model directories}"
: "${CUDA_VISIBLE_DEVICES:?Select allocated devices first}"
: "${WORK:?Set a private, short, absolute work path outside the repository}"
[[ "$WORK" = /* && "$MODELS" = /* && "$WORK" != "/" ]] || exit 2
case "${1:-}" in
  tts|asr) expected=1 ;;
  duplex) expected=3 ;;
  *) echo "Usage: bash deployment/serve.sh {tts|asr|duplex}" >&2; exit 2 ;;
esac
export VOICE_LAB_ROLE="$1"
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 VLLM_NO_USAGE_STATS=1
export TOKENIZERS_PARALLELISM=false
export XDG_CACHE_HOME="$WORK/cache/$1" TMPDIR="$WORK/tmp/$1"
mkdir -p "$XDG_CACHE_HOME" "$TMPDIR"
cd "$WORK"
python - "$expected" <<'PY'
import os, sys, torch
ids = os.environ["CUDA_VISIBLE_DEVICES"].split(",")
if len(set(ids)) != len(ids) or len(ids) != int(sys.argv[1]) or torch.cuda.device_count() != len(ids):
    raise SystemExit("Check the allocated CUDA device list and environment")
PY

if [[ "$1" = duplex ]]; then
  : "${RUNTIME:?Point RUNTIME at the prepared overlay}"
  [[ "$RUNTIME" = /* && -f "$RUNTIME/duplex.yaml" ]] || exit 2
  if [[ -f "$RUNTIME/local_condition.py" ]]; then
    : "${VOICE_LAB_REF:?Point VOICE_LAB_REF at your private codes file}"
    [[ -r "$VOICE_LAB_REF" ]] || exit 2
  fi
  export PYTHONPATH="$RUNTIME:$here" VLLM_HOST_IP=127.0.0.1 VLLM_RPC_BASE_PATH="$RUNTIME/tmp"
  export VLLM_WORKER_MULTIPROC_METHOD=spawn NCCL_SOCKET_IFNAME=lo GLOO_SOCKET_IFNAME=lo
  exec vllm serve "$MODELS/realtime1-mini-thinker" --omni \
    --deploy-config "$RUNTIME/duplex.yaml" --stage-init-timeout 900 --init-timeout 1200 \
    --served-model-name fishaudio/realtime1-mini-thinker --host 127.0.0.1 --port 8200 \
    --middleware loopback.Gate --disable-uvicorn-access-log
fi

export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 MAX_JOBS=4
export SPEAKER_SAMPLES_DIR="$WORK/empty"
mkdir -p "$SPEAKER_SAMPLES_DIR"
SGLANG_OMNI_ADMIN_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export SGLANG_OMNI_ADMIN_KEY
if [[ "$1" = tts ]]; then
  exec python -Bu "$here/loopback.py" serve --host 127.0.0.1 --port 8100 \
    --model-name drama-3 --model-path "$MODELS/drama-3" \
    --vocoder.factory.codec_path "$MODELS/drama-3/codec.pth" \
    --tts_engine.gpu_memory_fraction 0.48 \
    --tts_engine.factory.enable_async_decode true \
    --tts_engine.factory.async_decode_min_batch_size 3 \
    --vocoder.factory.stream_followup_stride_ramp '[10,12,16,20]' \
    --vocoder.factory.stream_followup_stride 32
else
  exec python -Bu "$here/loopback.py" serve --host 127.0.0.1 --port 8101 \
    --model-name qwen3-asr --model-path "$MODELS/Qwen3-ASR-1.7B" \
    --asr.engine.kv_cache_bytes 2GiB --asr.engine.max_running_requests 8 \
    --asr.engine.enable_torch_compile false
fi
