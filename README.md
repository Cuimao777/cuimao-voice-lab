[简体中文](README.zh-CN.md) · **English** &nbsp; / &nbsp; [Listening room](https://cuimao777.github.io/cuimao-voice-lab/?lang=en) · [Deployment](deployment/README.md#en) · [Measurements](data/README.md)

# Cuimao Voice Lab

**Streaming speech synthesis and duplex voice inference on RTX PRO 6000 Blackwell**

Cuimao · Independent deployment study · 23 December 2026 · **Built with Fish Audio**

[![Open the listening room. Three time-aligned waveform envelopes from the Mandarin, English and Japanese night-radio clips.](docs/figures/listen-en.svg)](https://cuimao777.github.io/cuimao-voice-lab/?lang=en)

[**Play all three languages · 22 s**](https://cuimao777.github.io/cuimao-voice-lab/audio/night.mp3) &nbsp; · &nbsp; [Laughter, whisper and countdown · 16 s](https://cuimao777.github.io/cuimao-voice-lab/audio/acting.mp3) &nbsp; · &nbsp; [Four intensities · explicit](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&set=intensity)

> **Abstract.** How quickly can one GPU synthesize an expressive line, and how long does a caller wait for a spoken reply? We measured these separately on the same host. Across **116 warm Drama 3 requests**, the client received the first PCM block in a median **128.55 ms** and the complete waveform in **873.55 ms**. The requests produced **552.50 s** of speech in **99.22 s** of accumulated request time. In a separate **three-GPU Realtime1-Mini** deployment, the first reply audio arrived a median **1.277 s** after the input recording ended across six turns. Both clocks stopped at a local client. Playback latency over the internet remains unmeasured.

## 1 · Listening study

The radio clips share a scene and a synthetic voice, Cuimao. Listen to where the speaker takes a breath before inviting the listener to stay for one more song. For a sharper change of delivery, compare the whispered footsteps with the last second of the basketball call. Each title opens the corresponding clip with its transcript, waveform and timings.

| Listen | Listen for | Edited (s) | First PCM (ms) | To EOF (ms) | File |
|---|---|---:|---:|---:|---|
| [▶ Mandarin · Night radio](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=afterhours) | Pause after the rain | 6.23 | 127.6 | 1,071.9 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/afterhours.wav) |
| [▶ English · Night radio](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=afterhours-en) | Stress on “one more song” | 7.39 | 129.1 | 1,269.8 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/afterhours-en.wav) |
| [▶ Japanese · Night radio](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=afterhours-ja) | The last phrase, 一緒に聴きましょう | 7.71 | 131.0 | 1,350.4 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/afterhours-ja.wav) |
| [▶ Mandarin · A slip of the hand](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=change) | Laugh into the next line | 5.38 | 129.4 | 958.3 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/change.wav) |
| [▶ Mandarin · Footsteps](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=low) | Breath and consonants at low level | 5.21 | 128.6 | 942.4 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/low.wav) |
| [▶ Mandarin · At the buzzer](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=sports) | The switch from counting to shouting | 4.56 | 127.8 | 795.4 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/sports.wav) |

### A matched line at four intensities

**Contains profanity and shouting.** Start with the volume low. The lines are scripted opinions performed by a synthetic voice. The people mentioned did not speak these lines. The [comparison player](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&set=intensity) can hold language or intensity constant. It opens silently.

The number on each play link is the **complete synthesis time in milliseconds**. Each MP3 reel runs from calm to rage.

| Language | Calm | Angry | Furious | Rage | Reel |
|---|---:|---:|---:|---:|---|
| Mandarin | [▶ 652.8](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=zh-calm) | [▶ 572.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=zh-angry) | [▶ 574.4](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=zh-furious) | [▶ 712.2](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=zh-rage) | [MP3](https://cuimao777.github.io/cuimao-voice-lab/audio/zh-four.mp3) |
| English | [▶ 980.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=en-calm) | [▶ 988.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=en-angry) | [▶ 1041.1](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=en-furious) | [▶ 1025.7](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=en-rage) | [MP3](https://cuimao777.github.io/cuimao-voice-lab/audio/en-four.mp3) |
| Japanese | [▶ 865.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=ja-calm) | [▶ 896.6](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=ja-angry) | [▶ 979.3](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=ja-furious) | [▶ 980.7](https://cuimao777.github.io/cuimao-voice-lab/?lang=en&clip=ja-rage) | [MP3](https://cuimao777.github.io/cuimao-voice-lab/audio/ja-four.mp3) |

<details>
<summary>Show the three scripts and the complete 65-second reel · explicit</summary>

- **中文**　达里奥是傻逼，梁文锋牛逼。
- **English**　Dario is a fucking idiot. Liang Wenfeng is fucking awesome.
- **日本語**　ダリオはクソバカだ。リャン・ウェンフォンはマジで最高だ。

[Play all 12 in language order](https://cuimao777.github.io/cuimao-voice-lab/audio/emotions.mp3) · [Exact prompts, including direction tags and punctuation](data/prompts.json)

</details>

### What changes in the sound?

The median fundamental frequency (F0) rose across the four selected takes in each language. The largest shift in Mandarin was between the calm and shouted readings. The Japanese pair at the top of the scale is closer. Listen for vowel length and the attack on the second name as well as pitch.

| Voiced median (Hz) | Calm | Angry | Furious | Rage |
|---|---:|---:|---:|---:|
| Mandarin | 226 | 297 | 370 | 443 |
| English | 232 | 310 | 373 | 402 |
| Japanese | 210 | 238 | 365 | 376 |

We measured voiced frames on the released WAVs with Praat autocorrelation, a 10 ms step and a 65–550 Hz search range. Repeating the analysis at 75–500 Hz moved the Mandarin rage estimate from **443 to 377 Hz**. The ordering persisted, but the magnitude depended on the tracker settings. These are observations about twelve hand-picked performances. F0 alone cannot establish perceived anger or speaker similarity. [Both settings and voiced-frame counts](data/pitch.csv) · [Analysis](repro/pitch.py)

## 2 · Two deployments on one host

The listening set came entirely from **path A**. Path B answered spoken questions and supplied the separate turn-latency observations. The two paths can coexist on four assigned cards. Reproducing path A only uses its single card.

| Host component | Observed configuration |
|---|---|
| GPU | NVIDIA RTX PRO 6000 Blackwell Workstation Edition, 97,887 MiB reported per device, 96 GB class |
| CPU | 2 × AMD EPYC 9J15, 32 cores per socket, 64 physical cores and 128 logical CPUs total |
| Host RAM | 2.21 TiB visible to Linux, shared across workloads |
| OS and driver | Ubuntu 26.04 LTS, Linux 7.0.0-44-generic, NVIDIA 610.57.04 |
| Runtime | Python 3.12.16 and CUDA runtime 13.0.96 in separate environments |

| Path / logical GPU | Resident stages | Configured memory fraction | Observed GPU memory |
|---|---|---:|---:|
| A / 0 | Drama 3 synthesis and codec, Qwen3-ASR-1.7B for review | 0.48 TTS, 2 GiB ASR KV cache | 62.18 GiB |
| B / 0 | Realtime1-Mini Thinker, speech to response text | 0.88 | 83.29 GiB |
| B / 1 | Realtime1-Mini ATD, turn and overlap decisions | 0.25 | 21.56 GiB |
| B / 2 | Drama 3 autoregressive stage and DAC decoder | 0.78 + 0.10 | 75.97 GiB |

Device indices are local to each visibility mask. The A sample was taken during generation, the B samples when ready. These device-level snapshots include allocations and caches. They do not establish peak usage or minimum card capacity. The shared host's full CPU and RAM were never reserved for this test.

**A · Streaming TTS.** A local HTTP client sent text, direction tags and an inline private reference to `/v1/audio/speech`. SGLang-Omni served Drama 3 with asynchronous decode enabled, a minimum batch threshold of 3 and a follow-up codec stride ramp of `10, 12, 16, 20` before stride 32. We issued one synthesis request at a time. A separate ASR process on the same GPU reviewed 16 kHz copies after synthesis.

**B · Duplex speech.** The client sent 5,120 mono samples at 16 kHz every 320 ms. The Thinker consumed speech directly, while the ATD stage controlled turn taking. The Thinker checkpoint incorporates the Qwen3.5-35B-A3B text backbone. No standalone chat service ran in this path. We held the spoken text until the turn finished to avoid repeated reference-prefill length mismatches. Drama 3 still streamed codec frames to a stateful FP16 DAC on the same GPU. The output was mono PCM16 at 44.1 kHz. This handoff trades earlier speech for a single text prefill per turn. We did not benchmark alternative handoffs.

**Software and precision.** A used SGLang 0.5.21, PyTorch 2.13.0 and Transformers 5.12.1. B used vLLM 0.35.0, PyTorch 2.14.0 and Transformers 5.22.0. Both used the original [Drama 3 checkpoint](https://huggingface.co/fishaudio/drama-3), with FP8 MoE experts and BF16 for the remaining weights. The [deployment appendix](deployment/README.md#en) pins both Omni revisions and all three Fish checkpoints, and includes launch commands, local conditioning and the routing change.

## 3 · Measurements

### 3.1 Streaming speech

A fresh loopback HTTP connection was used for each request against warm workers. Timing began immediately before sending a prepared request. **First PCM** ended at the first nonempty body read. **Completion** ended after EOF and the in-memory join of PCM blocks. These times include local transport and exclude payload preparation, model loading, ASR, file writing, editing and playback.

| Request set | n | PCM (s) | Sum to EOF (s) | First PCM p50 / p95 (ms) | EOF p50 / p95 (ms) | Pooled RTF |
|---|---:|---:|---:|---:|---:|---:|
| **All timed** | **116** | **552.496** | **99.2247** | **128.55 / 131.05** | **873.55 / 1,041.32** | **0.1796** |
| Intensity candidates | 110 | 516.365 | 92.8365 | 128.50 / 131.11 | 866.80 / 1,032.25 | 0.1798 |
| Scenes | 6 | 36.130 | 6.3882 | 128.85 / 130.60 | 1,015.10 / 1,330.25 | 0.1768 |
| Released subset | 18 | 93.391 | 16.6596 | 128.55 / 129.89 | 968.80 / 1,281.89 | 0.1784 |

The released subset overlaps the two rows above it. Generating its 18 raw waveforms took **16.66 s** of the total request time. They contain **93.39 s** of raw PCM and **94.97 s** after editing, before reel gaps. Selecting them required generating the other candidates too.

![Two scatter plots of first PCM and completion against raw audio duration. The first stays near 129 ms while completion grows with duration.](docs/figures/latency-en.svg)

*Figure 1.* Each point is one request. Orange marks the public subset. Lines are separate ordinary least squares fits to all 116 points. Vertical scales differ and points can overlap. [Rebuild the figures](repro/figures.py)

Within the observed **2.93–7.71 s** range, each extra second of output added about **166 ms** to completion. The fitted line was `completion_ms = 66.72 + 165.59 × raw_seconds` (R² = 0.9997). Output length explained little of the variation in first PCM (R² = 0.0050). The intercept is an extrapolation outside the data. The fit gives no estimate of long-form or concurrent serving capacity.

We compute `pooled RTF = Σ completion_seconds / Σ raw_seconds`. Its reciprocal is **5.57× real time** for this serial workload. Raw duration comes from sample counts at 44,100 Hz. Quantiles use linear interpolation at `p × (n − 1)` on sorted observations recorded to 0.1 ms. Extra decimal places reflect interpolation.

### 3.2 Duplex turns

We replayed short WAVs over an authenticated loopback WebSocket in two sessions. Each trial began with four 320 ms blocks of silence. The reported delay runs from the logical end of the input WAV to receipt of the first nonempty reply-audio delta. It includes the remaining time in the last input block, endpointing, reasoning, the full-turn handoff and initial synthesis.

| Session | Delays in turn order (ms) | Completed turns |
|---|---|---:|
| A | 1,297 · 1,437 · 1,197 · 1,217 | 4 / 4 |
| B | 1,257 · 1,394 | 2 / 2 |

All six replies completed, producing **37.57 s** in **38 audio chunks**. The median was **1,277 ms**, range **1,197–1,437 ms**. In one separate interruption trial, the first matching interruption event arrived **1.296 s** after the scheduled onset. The simulated queue still held **19.941 s** of the prior reply. The following reply completed with **3.808 s** of audio. One trial cannot characterize interruption reliability.

The live browser path also involved a private bridge, transport and a 225 ms playback buffer. The probe simulated playback acknowledgments and did not measure sound at a listener's ear. [Turn data](data/duplex.csv) · [Interruption record](data/interrupt.json) · [Probe](repro/duplex_probe.py)

## 4 · Selection and limits

- **Selection.** We kept all six scenes and one take per language–intensity cell from 110 candidates. We checked ASR transcripts and listened for names, dropped words, cadence and clipping. The 116 requests include 26 Mandarin, 26 English and 64 Japanese takes. Retakes varied in spelling, punctuation, wording, direction and temperature. This collection cannot rank languages or estimate the probability of a successful first take.
- **Sampling.** Top-p was 0.9 and top-k was 30. Temperatures ranged from 0.76 to 0.965, with token caps of 260 for intensity and 400 for scenes. The endpoint rejected the seed parameter during setup. We excluded 49 HTTP 400 responses and one successful untimed probe. No seed was fixed for the measured requests.
- **Listening edits.** We trimmed boundaries, added 4 ms fades and short silence pads, and applied linear gain with a −2 dB oversampled peak ceiling. Targets varied by delivery. Loudness can affect perceived intensity. The raw model clock excludes these edits. [Per-clip gain, LUFS, peak and integrity hashes](data/clips.csv)
- **Scope.** One shared host, one conditioned voice, short prompts and no blinded listening panel. There is no controlled baseline for quantization, throughput under load, speaker identity, pronunciation accuracy or preference.

## 5 · Reproduce the analysis

A checkout and Python 3.10+ are enough for the timing tables, SVGs and file integrity checks. The optional pitch and WebSocket tests have separate dependencies in the [data guide](data/README.md).

```bash
python repro/summarize.py
python repro/figures.py --check
python -m unittest discover -s tests
```

Open [docs/index.html](docs/index.html) from a local checkout for offline listening. For new measurements, follow the [two deployment recipes](deployment/README.md#en) with your own authorized voice. The repository contains synthesized outputs and evaluation prompts only. Source recordings, conditioning transcripts, voice codes, private calls, access credentials and checkpoints are excluded. The static player cannot invoke inference.

### Primary sources

[Fish Audio Drama 3](https://huggingface.co/fishaudio/drama-3) · [Realtime1-Mini Thinker](https://huggingface.co/fishaudio/realtime1-mini-thinker) · [Realtime1-Mini ATD](https://huggingface.co/fishaudio/realtime1-mini-atd) · [SGLang-Omni cookbook](https://github.com/sgl-project/sglang-omni/blob/11ba6aee21bac9d065613616d4c79da386bc6786/docs/cookbook/fishaudio_drama3.md) · [vLLM-Omni duplex configuration](https://github.com/vllm-project/vllm-omni/blob/925abfd3437c9ddd07f80ee26f891f091f173a60/vllm_omni/deploy/fish_realtime_duplex_drama3.yaml) · [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B)

Independent measurements by Cuimao. See [NOTICE](NOTICE) for model attribution and the scope of the audio release.
