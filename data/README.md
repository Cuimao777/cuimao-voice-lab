[Report](../README.md) · [中文报告](../README.zh-CN.md) · [Listening room](https://cuimao777.github.io/cuimao-voice-lab/) · [Deployment](../deployment/README.md)

# Data guide · 数据说明

**Built with Fish Audio** · Snapshot 2026-12-23

## Files / 文件

| File | Unit | Contents / 内容 |
|---|---|---|
| [takes.csv](takes.csv) | 116 requests | Every timed synthesis, including the 98 unreleased takes. 全部计时请求，含未公开声音的 98 条。 |
| [clips.csv](clips.csv) | 18 clips | Join to takes on `take`. Edited WAV frame counts, applied gain, integrated LUFS, oversampled peak estimates and SHA-256 of the two released encodings. 按 `take` 关联，含成品采样点、增益、综合响度、峰值估算及两种成品的校验值。 |
| [prompts.json](prompts.json) | 18 inputs | Released synthesis directions, text, temperature and decoding limits. Includes explicit language. 实际测试台词和采样参数，含粗口。 |
| [pitch.csv](pitch.csv) | 36 observations | Two pitch ranges per clip. `frames` counts analysis windows and `voiced` counts windows with positive F0. 每条两套基频范围，分别记录分析帧数和有声帧数。 |
| [duplex.csv](duplex.csv) | 6 turns | Session and turn, input frames, first/last audio events, delay from input end, output bytes and chunk count. 逐轮记录输入长度、首末音频事件、等待时间、回答字节数和分块数。 |
| [interrupt.json](interrupt.json) | 1 trial | A separate barge-in probe. 单独一次插话打断测试。 |

Take IDs are stable, anonymized join keys. Their numerical order does not represent generation order. An empty `clip` field denotes an unreleased candidate. The full 110-candidate intensity pool included wording and pronunciation experiments. Only the 18 released prompts are supplied. The listening room uses normalized display text, with the original inputs available in the JSON.

样本编号用于关联，不表示生成顺序。`clip` 留空表示未入选。110 条情绪候选包含措辞和读音试验，只有入选 18 条的实际输入公开。播放器显示整理过的字幕，JSON 保留生成时的原文和表演提示。

## Timing / 计时

- **TTS**　`raw_s = pcm_frames / 44100`. Divide `completion_ms` by 1,000 before computing the pooled real-time factor. A new loopback connection is included for each request. The prompt was already assembled before the clock started. 每条计时包含重新建立本机连接，请求体提前准备好。计算 RTF 前先把毫秒换算为秒。
- **Duplex**　`input_frames` counts only the original 16 kHz signal. First and last delta timestamps are seconds since the trial began. `after_input_ms ≈ 1000 × (first_delta_s − 1.28 − input_frames / 16000)`. Timestamps and delays were rounded independently. `output_s = output_bytes / 88200`. The last delta is independent of when playback finished. 输入采样点不含前置 1.28 秒静音。首末音频时间戳以本轮开始为零点，和延迟分别舍入。末包到达时间与播放完成时间不同。
- **Interrupt**　The second WAV was scheduled on a 320 ms boundary after the first reply started. The first matching speech-start, buffer-clear or cancellation signal ended the clock. Queue duration is simulated. 第一个回答开始后，第二条 WAV 对齐 320 毫秒边界插入。收到首个匹配的开始说话、清空缓冲或取消事件即停表，剩余队列时长来自模拟播放。

## Listening edits / 后期处理

All individual WAVs are mono PCM16 at 44.1 kHz. The MP3 copies use 192 kb/s. The edit keeps approximately 60 ms before and 115 ms after an amplitude gate, applies 4 ms fades, then adds 55 ms of leading and 95 ms of trailing silence. A constant gain aims for −21, −20.5, −19.8 and −19.2 LUFS across the four intensities. The six scene targets are −21, −21, −21, −20, −24 and −20 LUFS in playlist order. Gain is limited by the estimated peak after 4× polyphase resampling. `peak_4x_dbtp` is this WAV-based estimate, not a certified meter reading. Reels add 515 ms between clips and an extra 405 ms between language groups in the twelve-clip reel. The displayed envelopes use 192 normalized RMS bins per clip and an exponent of 0.62.

单条 WAV 为 44.1 kHz 单声道 PCM16，MP3 为 192 kb/s。按幅度门限裁切时尽量保留前 60 毫秒和后 115 毫秒，做 4 毫秒淡入淡出后，再补前 55 毫秒、后 95 毫秒静音。四档情绪的目标综合响度依次为 −21、−20.5、−19.8 和 −19.2 LUFS。六条场景按播放顺序依次为 −21、−21、−21、−20、−24 和 −20 LUFS。线性增益受四倍多相重采样后的峰值约束，峰值列是对 WAV 的估算。连听版在单条之间加入 515 毫秒间隔，12 条合集在切换语言时再加 405 毫秒。每条显示波形独立归一化，使用 192 个 RMS 区间和 0.62 次幂。

## Offline validation / 离线检查

```bash
python repro/summarize.py --json
python repro/figures.py --check
python -m unittest discover -s tests -v
```

The default path uses only the standard library. For all seven tests and the optional acoustic analysis, use a separate Python 3.12 environment and run these commands from the repository root. The WebSocket test uses synthetic PCM on loopback. Pitch estimates can differ slightly across platforms.

基础统计只需 Python 标准库。在独立的 Python 3.12 环境中，从仓库根目录运行下列命令可做全部七项测试和基频复核。WebSocket 测试仅在本机使用人工构造的 PCM。不同平台的基频结果可能有细微差异。

```bash
python -m pip install 'aiohttp==3.14.5' 'praat-parselmouth==0.4.7'
python -m unittest discover -s tests -v
python repro/pitch.py --check
```

The reference recording, reference transcript, codec representation and all private conversations are excluded. The published timing tables can be recomputed without them. An exact voice or bitwise rerender cannot be reconstructed from these measurements.

参考录音、参考文本、语音编码和私有通话均未发布。复算计时表无需这些材料。数据无法保证重建相同的音色或逐采样点一致的输出。
