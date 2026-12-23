[English report](../README.md) · [中文报告](../README.zh-CN.md) · [Data / 数据](../data/README.md)

# Deployment notes · 部署与复现

**Built with Fish Audio** · Linux / CUDA 13 · Single-host experiments

<a id="en"></a>
## English

Path A generated the 18 published clips, using one GPU for both speech synthesis and post-generation ASR. Path B used three different GPUs for duplex conversation. Choose either path. There is no dependency on a separate Qwen chat server. The probes run on the inference host.

**What was verified.** The reported measurements came from the private deployment. The public recipes reconstruct its settings. We generated both variants of the vLLM-Omni overlay against the pinned source and compared the parsed YAML, routing logic and session runner with the deployed versions. We checked the SGLang-Omni CLI in the installed environment and tested both probe protocols against local fixtures. A fresh installation from this guide has not been benchmarked end to end. The public ports, access header, reference loader and short dialogue instruction are replacements for the private integration.

<a id="zh"></a>
## 中文

方案 A 在同一张卡上运行语音合成和生成后的 ASR 复核，产出了公开的 18 条样音。方案 B 另用三张卡运行实时对话。两套方案可以独立搭建，都不需要另起 Qwen 聊天服务。测量程序在推理主机本地运行。

**验证范围。** 报告数字来自实际私有部署。我们在固定版本的源码上构建了公开版的两种 vLLM-Omni 配置，并与实际部署逐项对照了解析后的 YAML、文本路由及会话处理代码。SGLang-Omni 命令行入口在已安装环境中做过检查，两个测量客户端通过了本机模拟服务测试。公开版没有从干净环境重新跑完 GPU 基准，端口、鉴权请求头、音色加载方式和简短对话指令均已改为通用示例。

## 1 · Version ledger / 版本记录

| Component / 组件 | Pinned revision / 固定版本 | Role / 作用 |
|---|---|---|
| [Drama 3](https://huggingface.co/fishaudio/drama-3/tree/9718202c34c295af2c12a665b715f2669797a2c3) | `9718202c34c295af2c12a665b715f2669797a2c3` | A + B · codec included / 含编解码器 |
| [Realtime1-Mini Thinker](https://huggingface.co/fishaudio/realtime1-mini-thinker/tree/ef956067ef3ec89fc59d9391719b5472854d8a59) | `ef956067ef3ec89fc59d9391719b5472854d8a59` | B · speech reasoning / 语音推理 |
| [Realtime1-Mini ATD](https://huggingface.co/fishaudio/realtime1-mini-atd/tree/3fd38d6f911f669452215168e4f97811acee70f7) | `3fd38d6f911f669452215168e4f97811acee70f7` | B · turn controller / 轮次判断 |
| [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B/tree/7278e1e70fe206f11671096ffdd38061171dd6e5) | `7278e1e70fe206f11671096ffdd38061171dd6e5` | A · transcript review / 转写复核 |
| [SGLang-Omni](https://github.com/sgl-project/sglang-omni/tree/11ba6aee21bac9d065613616d4c79da386bc6786) | `11ba6aee21bac9d065613616d4c79da386bc6786` | A · SGLang 0.5.21 |
| [vLLM-Omni](https://github.com/vllm-project/vllm-omni/tree/925abfd3437c9ddd07f80ee26f891f091f173a60) | `925abfd3437c9ddd07f80ee26f891f091f173a60` | B · vLLM 0.35.0 |

| Environment / 环境 | Python | PyTorch | Transformers | Triton | FlashInfer Python | CUDA runtime |
|---|---|---|---|---|---|---|
| A | 3.12.16 | 2.13.0 | 5.12.1 | 3.7.1 | 0.6.18 | 13.0.96 |
| B | 3.12.16 | 2.14.0 | 5.22.0 | 3.8.0 | 0.7.6.post1 | 13.0.96 |

Local Fish model directories occupied **41.50 GB** (Drama 3), **72.36 GB** (Thinker) and **9.75 GB** (ATD), approximately **123.61 GB** in decimal units including metadata. Add space for ASR, environments, downloads and compilation caches. Disk size and GPU residency are different quantities.

本次三份 Fish 模型目录合计约 **123.61 GB**，含元数据，按十进制计算。Drama 3 约 41.50 GB，Thinker 约 72.36 GB，ATD 约 9.75 GB。ASR、虚拟环境、下载缓存和编译缓存需要额外空间。磁盘占用不能直接换算成显存要求。

## 2 · Local setup / 本机准备

Run Bash from the repository root. Use a fresh, private directory **outside the checkout**, a compatible CUDA toolchain, Git, `uv` and the Hugging Face `hf` CLI. Review each model's terms before downloading. Preserve the scheduler's device allocation. On an unmanaged host, set `CUDA_VISIBLE_DEVICES` to the IDs or UUIDs of your allocated cards in stage order.

从仓库根目录运行 Bash。准备兼容的 CUDA 开发工具、Git、`uv` 和 Hugging Face 的 `hf` 命令行工具。工作目录放在仓库外，下载前查阅权重条款。有调度器时沿用分配的 GPU。自行管理机器时，按阶段顺序把已获分配的 GPU ID 或 UUID 写进 `CUDA_VISIBLE_DEVICES`。

```bash
umask 077
export LAB="$PWD"
export WORK="$HOME/voice-lab-run"
export MODELS="$WORK/models"
mkdir -p "$MODELS" "$WORK/private"
export VOICE_LAB_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(40))')"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
hf download fishaudio/drama-3 --revision 9718202c34c295af2c12a665b715f2669797a2c3 \
  --local-dir "$MODELS/drama-3"
```

Keep the same token in the worker and probe environments, refresh it for a new session, and keep logs private. The [launcher](serve.sh) binds only to `127.0.0.1`. Its [ASGI middleware](loopback.py) checks the bearer token and restricts routes. The measurements used an authenticated local bridge for interactive access. There is no inference URL, account or tunnel in this release.

同一轮测试的服务和客户端共用临时令牌。重新启动整套服务时换新令牌，日志留在本地。公开版只绑定本机回环地址，按服务限制可用路由。原部署的浏览器通过私有鉴权转发访问模型，这里没有发布推理地址、账号或隧道。

## 3 · A / Streaming TTS · 单卡流式合成

Expose one allocated GPU. The original run kept the ASR worker resident throughout. You can omit it for a standalone synthesis check but should disclose the different memory conditions. The ASR worker only transcribes on request. Use `POST /v1/audio/transcriptions` with a 16 kHz WAV, `model=qwen3-asr` and the target language after the speech timer stops.

只暴露一张已分配的卡。原实验全程保留 ASR 进程。只测试合成可以省略 ASR，比较显存时需说明差异。启动 ASR 进程不会自动转写。原流程在合成计时结束后，把 16 kHz WAV、`model=qwen3-asr` 和目标语种发送到 `POST /v1/audio/transcriptions`。

```bash
hf download Qwen/Qwen3-ASR-1.7B --revision 7278e1e70fe206f11671096ffdd38061171dd6e5 \
  --local-dir "$MODELS/Qwen3-ASR-1.7B"
git clone https://github.com/sgl-project/sglang-omni.git "$WORK/sgl"
git -C "$WORK/sgl" checkout --detach 11ba6aee21bac9d065613616d4c79da386bc6786
uv venv --python 3.12 "$WORK/env-a"
source "$WORK/env-a/bin/activate"
uv pip install --prerelease=allow -e "$WORK/sgl[fishaudio]"
uv pip check
bash "$LAB/deployment/serve.sh" tts >"$WORK/tts.log" 2>&1 & TTS_PID=$!
bash "$LAB/deployment/serve.sh" asr >"$WORK/asr.log" 2>&1 & ASR_PID=$!
```

Wait for both authenticated health checks to return HTTP 200. One observed startup reached TTS health at approximately 63 s and ASR health at 34 s. The two processes started together. These observations are separate from synthesis times.

等待两个服务健康检查均返回 HTTP 200。一次启动中观测到 TTS 约 63 秒就绪，ASR 约 34 秒就绪。两进程同时启动，用时不能相加，也没有计入单次生成时间。

```bash
python - <<'PY'
import http.client, os
for port in (8100, 8101):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.request("GET", "/health", headers={"Authorization": "Bearer " + os.environ["VOICE_LAB_TOKEN"]})
    print(port, c.getresponse().status)
    c.close()
PY
python "$LAB/repro/tts_probe.py" --clip afterhours
```

For the conditioned path, place your own authorized mono, 24 kHz PCM16 reference and its UTF-8 transcript outside the repository. Use an unmeasured warm request first, then record the second result. The downloadable clips contain only synthesized outputs.

带音色条件时，在仓库外准备自己的已授权 24 kHz、单声道、PCM16 参考录音和 UTF-8 对应文本。先预热一次，第二次开始记录。公开样音仅含合成结果。

```bash
voice=(--reference "$WORK/private/voice.wav" --transcript "$WORK/private/voice.txt")
python "$LAB/repro/tts_probe.py" --clip afterhours "${voice[@]}"
python "$LAB/repro/tts_probe.py" --clip afterhours "${voice[@]}" --out "$WORK/private/take.wav"
```

The [client](../repro/tts_probe.py) uses `stream=true`, `response_format=pcm` and the selected entry in [prompts.json](../data/prompts.json). The explicit clips require `--allow-explicit`. No seed is sent. To stop just the jobs launched above, run `kill "$TTS_PID" "$ASR_PID"` in the same shell while both are your active jobs.

客户端按公开的实际输入请求流式 PCM。含粗口的样音需要加 `--allow-explicit`，请求不传随机种子。如果这两个后台进程仍是当前终端刚启动的任务，用 `kill "$TTS_PID" "$ASR_PID"` 单独结束它们。

## 4 · B / Duplex speech · 三卡对话

Use a separate environment and expose three allocated devices. Reuse the same Drama 3 directory. The stage map below comes from the deployed YAML. Each stage uses tensor parallel size 1, four maximum sequences and no prefix caching. MPS was disabled. The session cap of two was a configuration value. The interactive gateway admitted one call at a time.

另建独立环境，暴露三张已分配的 GPU，复用同一份 Drama 3 目录。下表来自实际部署配置。各阶段张量并行度为 1，最多 4 条序列，关闭前缀缓存和 MPS。引擎会话上限设为 2，实际交互入口一次只接一个通话。

| Stage / 阶段 | Logical GPU / 逻辑卡 | Context cap / 上下文上限 | Batched tokens / 批量上限 | Memory fraction / 显存参数 |
|---|---:|---:|---:|---:|
| Thinker | 0 | 16,384 | 4,096 | 0.88 |
| ATD | 1 | 16,384 | 1,024 | 0.25 |
| Drama 3 AR | 2 | 8,192 | 4,096 | 0.78 |
| DAC | 2 | 65,536 | 65,536 | 0.10 |

```bash
hf download fishaudio/realtime1-mini-thinker --revision ef956067ef3ec89fc59d9391719b5472854d8a59 \
  --local-dir "$MODELS/realtime1-mini-thinker"
hf download fishaudio/realtime1-mini-atd --revision 3fd38d6f911f669452215168e4f97811acee70f7 \
  --local-dir "$MODELS/realtime1-mini-atd"
git clone https://github.com/vllm-project/vllm-omni.git "$WORK/omni"
git -C "$WORK/omni" checkout --detach 925abfd3437c9ddd07f80ee26f891f091f173a60
uv venv --python 3.12 "$WORK/env-b"
source "$WORK/env-b/bin/activate"
uv pip install 'vllm==0.35.0' 'transformers==5.22.0' -r "$WORK/omni/requirements/cuda.txt" \
  'setuptools>=77,<81' ninja nvidia-cuda-nvcc nvidia-cuda-crt nvidia-cuda-runtime \
  nvidia-cuda-cccl librosa 'aiohttp==3.14.5'
VLLM_OMNI_TARGET_DEVICE=cuda uv pip install --no-deps -e "$WORK/omni"
uv pip check
export RUNTIME="$WORK/duplex"
python "$LAB/repro/prepare_duplex.py" --source "$WORK/omni" --models "$MODELS" --output "$RUNTIME"
```

**Optional voice conditioning.** Before launch, substitute the following overlay for the default one. The [encoder](../repro/local_condition.py) runs on logical GPU 2 and writes one private file with ten codec columns per frame and the input transcript. Keep it outside the checkout. The generated overlay reads it locally. Skip this block for an unconditioned probe.

**可选的自备音色。** 若要接入自己的授权音色，启动前改用下面的配置目录。编码程序在逻辑卡 2 上运行，生成每帧含 10 列编码及对应参考文本的私有文件。文件留在仓库外，由本机运行时读取。使用默认音色时跳过本段。

```bash
export VOICE_LAB_REF="$WORK/private/condition.safetensors"
python "$LAB/repro/local_condition.py" --model "$MODELS/drama-3" \
  --wav "$WORK/private/voice.wav" --transcript "$WORK/private/voice.txt" --output "$VOICE_LAB_REF"
export RUNTIME="$WORK/duplex-conditioned"
python "$LAB/repro/prepare_duplex.py" --source "$WORK/omni" --models "$MODELS" \
  --output "$RUNTIME" --conditioned
```

The [overlay builder](../repro/prepare_duplex.py) checks the source commit and patch anchors before writing a new import tree. It preserves the checkout. On the Drama 3 branch it sends `router.spoken_full.strip()` only when `finished` is true, keeping other backends intact. The ATD timeout changes from 0.5 to 5.0 seconds as a failure bound. There is no fixed five-second delay. A shared-memory connector ramps codec chunks through 6, 8, 12, 16, 24 and 32 frames before 64, with 32 frames of left context.

脚本先检查源码提交和替换位置，再生成独立的可导入副本，保留上游工作树。仅在 Drama 3 路由中等到 `finished` 为真时发送完整的 `router.spoken_full.strip()`。ATD 超时上限从 0.5 秒调到 5.0 秒，正常回答无需固定等待 5 秒。共享内存连接器按 6、8、12、16、24、32 帧递增，再到 64 帧，左侧上下文保留 32 帧。

```bash
bash "$LAB/deployment/serve.sh" duplex >"$WORK/duplex.log" 2>&1 & DUPLEX_PID=$!
```

Wait for authenticated `GET /health` on port 8200, then send a private 16 kHz mono PCM16 question. Use one invocation as a warm-up. Pass multiple WAVs to keep turns in one session. One observed start including the private primer took about 120 s. The primer is not distributed.

等待 8200 端口的鉴权健康检查就绪，再发送自己的 16 kHz 单声道 PCM16 问题。先单独跑一次预热。一次命令传入多条 WAV 即可在同一会话连续提问。原部署一次包含私有预热的启动约用时 120 秒，私有预热素材没有随仓库发布。

```bash
python "$LAB/repro/duplex_probe.py" "$WORK/private/question.wav"
python "$LAB/repro/duplex_probe.py" "$WORK/private/question.wav" "$WORK/private/followup.wav"
```

The [probe](../repro/duplex_probe.py) sends silence after the WAV and schedules cumulative playback acknowledgments. It prints numeric timings and discards reply audio and text. End the running job from its launching shell with `kill "$DUPLEX_PID"`.

客户端在 WAV 结束后继续按麦克风节奏送静音，并按模拟播放进度累计确认。只输出计时与数量，不保存回答内容。测试结束后，在启动它的终端中用 `kill "$DUPLEX_PID"` 停止对应任务。

## 5 · Portability / 移植注意事项

The host used environment-local CUDA 13 libraries, compiler caches and a private temporary directory. FlashInfer JIT required the unversioned CUDA runtime and NVRTC linker names. On this host, the wheel's CUDA math declarations also needed a compiler compatibility adjustment. Check your own toolchain first. The supplied launchers do not edit system headers, install drivers, assign GPUs or publish a network service. Installation commands specify the measured core dependencies, without freezing all transitive packages.

本次主机使用环境内的 CUDA 13 库、编译缓存与私有临时目录。FlashInfer 即时编译依赖 CUDA Runtime 和 NVRTC 的无版本号链接名。这台机器还调整了虚拟环境内 CUDA 数学头文件的声明，以兼容编译器。迁移前应先检查自己的工具链。公开脚本不会改系统头文件、安装驱动、分配 GPU 或开放公网服务。安装命令记录了实测核心依赖，未锁定所有间接依赖。
