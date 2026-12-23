**简体中文** · [English](README.md) &nbsp; / &nbsp; [进入试听室](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh) · [部署手册](deployment/README.md#zh) · [数据与复算](data/README.md)

# Cuimao Voice Lab

**在 RTX PRO 6000 Blackwell 上部署流式语音合成与全双工对话**

Cuimao · 独立推理实验报告 · 2026 年 12 月 23 日 · **Built with Fish Audio**

[![点击进入试听室。三行分别对应中文、英语和日语深夜电台样音，横轴按同一时间尺度绘制。](docs/figures/listen-zh.svg)](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh)

[**▶ 深夜电台三语连听 · 22 秒**](https://cuimao777.github.io/cuimao-voice-lab/audio/night.mp3) &nbsp; · &nbsp; [▶ 笑场、耳语与压哨绝杀 · 16 秒](https://cuimao777.github.io/cuimao-voice-lab/audio/acting.mp3) &nbsp; · &nbsp; [▶ 四档情绪对照 · 含粗口](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&set=intensity)

> **摘要**　输入一句台词，多久能收到第一段声音？如果改成语音通话，说完一句话又得等多久？我们在同一台服务器上分别测量了这两个过程。单卡 Drama 3 完成 **116 次热态合成**，首包中位数为 **128.55 毫秒**，整句耗时中位数为 **873.55 毫秒**。累计用时 **99.22 秒**，生成 **552.50 秒**原始语音。另一套三卡 Realtime1-Mini 部署完成了 6 轮语音问答，从输入录音结束到收到回答首包的中位数为 **1.277 秒**。两项计时都止于服务器本机客户端，公网用户实际听到声音的时间仍待测量。

## 1　先听声音

前三条用 Cuimao 合成声线讲同一场夜雨。可以留意说话人在邀请听众再听一首歌之前，停在哪里、怎样换气。再对比走廊里的耳语和球赛最后一秒的欢呼。点击曲名可以单独查看台词、波形和生成耗时。

| 试听 | 听感观察点 | 成品时长 (s) | 首包 (ms) | 整句 (ms) | 文件 |
|---|---|---:|---:|---:|---|
| [▶ 中文 · 凌晨两点](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=afterhours) | “雨还没停”之后的停顿 | 6.23 | 127.6 | 1,071.9 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/afterhours.wav) |
| [▶ 英文 · 凌晨两点](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=afterhours-en) | “one more song”的重音 | 7.39 | 129.1 | 1,269.8 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/afterhours-en.wav) |
| [▶ 日文 · 凌晨两点](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=afterhours-ja) | “一緒に聴きましょう”的句尾 | 7.71 | 131.0 | 1,350.4 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/afterhours-ja.wav) |
| [▶ 中文 · 没按错](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=change) | 笑声接回台词的一瞬间 | 5.38 | 129.4 | 958.3 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/change.wav) |
| [▶ 中文 · 走廊尽头](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=low) | 低音量下的气声和辅音 | 5.21 | 128.6 | 942.4 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/low.wav) |
| [▶ 中文 · 压哨绝杀](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=sports) | 倒数最后一秒到欢呼的转折 | 4.56 | 127.8 | 795.4 | [WAV](https://cuimao777.github.io/cuimao-voice-lab/audio/sports.wav) |

### 同一句话的四档情绪

**这组样音含粗口和高声喊叫，建议先调低音量。** 台词为合成声音表演的主观表达，台词中提及的人物没有参与录音。进入[情绪对照播放器](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&set=intensity)，点行首可固定语言连听四档情绪，点列头可固定情绪比较三种语言。打开页面不会自动播放。

下表每个播放链接的数字是该条样音的**整句生成耗时，单位为毫秒**。最右侧按平静到极端愤怒的顺序连播。

| 语言 | 平静 | 生气 | 非常生气 | 极端愤怒 | 连听 |
|---|---:|---:|---:|---:|---|
| 中文 | [▶ 652.8](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=zh-calm) | [▶ 572.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=zh-angry) | [▶ 574.4](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=zh-furious) | [▶ 712.2](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=zh-rage) | [MP3](https://cuimao777.github.io/cuimao-voice-lab/audio/zh-four.mp3) |
| 英语 | [▶ 980.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=en-calm) | [▶ 988.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=en-angry) | [▶ 1041.1](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=en-furious) | [▶ 1025.7](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=en-rage) | [MP3](https://cuimao777.github.io/cuimao-voice-lab/audio/en-four.mp3) |
| 日语 | [▶ 865.9](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=ja-calm) | [▶ 896.6](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=ja-angry) | [▶ 979.3](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=ja-furious) | [▶ 980.7](https://cuimao777.github.io/cuimao-voice-lab/?lang=zh&clip=ja-rage) | [MP3](https://cuimao777.github.io/cuimao-voice-lab/audio/ja-four.mp3) |

<details>
<summary>展开三语台词与 65 秒完整连听版，含粗口</summary>

- **中文**　达里奥是傻逼，梁文锋牛逼。
- **English**　Dario is a fucking idiot. Liang Wenfeng is fucking awesome.
- **日本語**　ダリオはクソバカだ。リャン・ウェンフォンはマジで最高だ。

[▶ 连听 12 条情绪样音](https://cuimao777.github.io/cuimao-voice-lab/audio/emotions.mp3) · [查看每条实际输入的情绪标签、标点与采样参数](data/prompts.json)

</details>

### 情绪增强时，声音发生了什么变化？

入选样音中，三种语言的基频中位数都随情绪档位上升。中文从平静到怒吼的变化最明显。日语最后两档的中位数比较接近，建议同时听元音拖长了多少，以及第二个人名起音时的力度。

| 有声帧基频中位数 (Hz) | 平静 | 生气 | 非常生气 | 极端愤怒 |
|---|---:|---:|---:|---:|
| 中文 | 226 | 297 | 370 | 443 |
| 英语 | 232 | 310 | 373 | 402 |
| 日语 | 210 | 238 | 365 | 376 |

我们用 Praat 的自相关法分析公开 WAV，步长为 10 毫秒，基频搜索范围为 65–550 Hz，只统计有声帧。把范围改为 75–500 Hz 后，中文极端愤怒一条的中位数由 **443 Hz 降到 377 Hz**。四档排序仍然一致，差距的大小却依赖测量参数。这是对 12 条人工入选样音的描述，单靠基频无法判断听众感受到多强的愤怒，也无法证明声线还原度。[两套参数与有声帧数](data/pitch.csv) · [分析脚本](repro/pitch.py)

## 2　部署方式与机器资源

**这 18 条样音全部由方案 A 生成。** 方案 B 接收语音问题、判断轮次并回答，用于单独测量通话等待时间。两套服务可以分配到四张卡上同时运行。只复现样音生成流程时，按方案 A 使用一张卡即可。

| 主机资源 | 本次实际配置 |
|---|---|
| GPU | NVIDIA RTX PRO 6000 Blackwell Workstation Edition，96 GB 级，每张系统报告 97,887 MiB |
| CPU | 2 × AMD EPYC 9J15，每颗 32 核，共 64 个物理核心、128 个逻辑处理器 |
| 主机内存 | Linux 可见约 2.21 TiB，由多项工作负载共享 |
| 系统与驱动 | Ubuntu 26.04 LTS，Linux 7.0.0-44-generic，NVIDIA 610.57.04 |
| 基础运行环境 | 两套独立 Python 环境，均使用 Python 3.12.16、CUDA Runtime 13.0.96 |

| 方案 / 逻辑卡号 | 驻留组件 | 显存相关参数 | 显存占用快照 |
|---|---|---:|---:|
| A / 0 | Drama 3 合成与编解码，同卡 Qwen3-ASR-1.7B 用于复核 | TTS 0.48，ASR 的 KV 缓存为 2 GiB | 62.18 GiB |
| B / 0 | Realtime1-Mini Thinker，接收语音并生成回答文本 | 0.88 | 83.29 GiB |
| B / 1 | Realtime1-Mini ATD，负责说话轮次和重叠语音判断 | 0.25 | 21.56 GiB |
| B / 2 | Drama 3 自回归生成与 DAC 解码共用一张卡 | 0.78 + 0.10 | 75.97 GiB |

卡号按各自进程可见的 GPU 重新编号。方案 A 在生成时取样，方案 B 在服务就绪后取样。显存数字包含框架预留和缓存，峰值及最低显存要求尚未测定。整机 CPU 和内存也没有全部分配给本次实验。

**方案 A　单卡流式合成。** 本机 HTTP 客户端将文本、表演标签和私有参考材料随请求一起发往 `/v1/audio/speech`。SGLang-Omni 启用异步解码，最小批量阈值设为 3，后续编解码步长按 `10、12、16、20` 递增，之后固定为 32。测试期间一次只发一个合成请求。每条完成后另转成 16 kHz，交给同卡独立的 ASR 进程复核。

**方案 B　三卡全双工对话。** 客户端每 320 毫秒发送 5,120 个 16 kHz 单声道采样点。Thinker 直接处理语音，ATD 并行判断说话轮次。Thinker 权重已包含源自 Qwen3.5-35B-A3B 的文本骨干，这条链路没有另起聊天模型服务。为了避开重复提交参考前缀时出现的长度不一致问题，我们等这一轮回答文本完整后再交给 Drama 3，每轮做一次文本预填充。之后，语音编码帧仍然流式送入同卡的有状态 FP16 DAC，输出 44.1 kHz 单声道 PCM16。这个取舍推迟了合成开始的时点，本次没有对其他交接策略做对照实验。

**软件版本与权重精度。** 方案 A 采用 SGLang 0.5.21、PyTorch 2.13.0 和 Transformers 5.12.1。方案 B 采用 vLLM 0.35.0、PyTorch 2.14.0 和 Transformers 5.22.0。两套方案使用同一份 [Drama 3 原始权重](https://huggingface.co/fishaudio/drama-3)，MoE 专家权重为 FP8，其余权重为 BF16。[部署手册](deployment/README.md#zh)列出两套 Omni 源码提交、三份 Fish 权重版本、启动命令、自备授权音色的接入方式和文本交接改动。

## 3　如何计时，结果怎样

### 3.1　单卡合成

服务预热后，每次请求重新建立本机 HTTP 连接。客户端准备好请求体，紧接着在发出请求前启动计时器。**首包**计到第一次读到非空音频数据，**整句**计到读完整个响应并在内存中拼接完 PCM。计时包含本机传输，排除了请求体准备、模型加载、ASR、文件落盘、剪辑和播放。

| 请求集合 | n | 原始音频 (s) | 累计耗时 (s) | 首包 p50 / p95 (ms) | 整句 p50 / p95 (ms) | 合并 RTF |
|---|---:|---:|---:|---:|---:|---:|
| **全部计时请求** | **116** | **552.496** | **99.2247** | **128.55 / 131.05** | **873.55 / 1,041.32** | **0.1796** |
| 情绪候选 | 110 | 516.365 | 92.8365 | 128.50 / 131.11 | 866.80 / 1,032.25 | 0.1798 |
| 场景样音 | 6 | 36.130 | 6.3882 | 128.85 / 130.60 | 1,015.10 / 1,330.25 | 0.1768 |
| 公开子集 | 18 | 93.391 | 16.6596 | 128.55 / 129.89 | 968.80 / 1,281.89 | 0.1784 |

最后一行是前面两组的入选子集，不能再次累加。公开的 18 条样音本身用了 **16.66 秒**生成，原始音频共 **93.39 秒**，剪辑后共 **94.97 秒**，未计连听版的间隔。为了选出这 18 条，还生成了其余候选，因此复盘本次实验应看全部 116 次的累计耗时。

![左图为首包时间与原始时长，右图为整句耗时与原始时长。首包集中在约 129 毫秒，整句耗时随输出时长增加。](docs/figures/latency-zh.svg)

*图 1　每个点对应一次请求，橙色表示公开样音。两条直线分别用全部 116 次请求做普通最小二乘拟合。两图纵轴尺度不同，部分数据点重叠。* [重绘图表](repro/figures.py)

在本批 **2.93–7.71 秒**的音频范围内，输出每增加一秒，整句合成耗时平均增加约 **166 毫秒**。拟合结果为 `整句耗时（毫秒）= 66.72 + 165.59 × 原始音频时长（秒）`，R² 为 0.9997。首包时间随音频长度的变化很小，R² 为 0.0050。截距位于实测范围之外，不能解释成固定启动成本。这条曲线也不能用来估算长篇朗读或多人并发的速度。

合并实时率按 `RTF = 所有请求耗时之和 ÷ 所有原始音频时长之和` 计算，取倒数得到本次串行生成约 **5.57 倍实时速度**。原始时长按 44,100 Hz 的采样点数计算。请求计时记录到 0.1 毫秒，分位数在排序后的 `p × (n − 1)` 位置做线性插值，表格中多出的小数位来自插值。

### 3.2　三卡对话

测试用本机鉴权 WebSocket 分两次会话回放短 WAV，每轮先发送四块 320 毫秒的静音。计时从输入 WAV 的逻辑结尾开始，直到收到回答的第一块非空音频。它包含输入末帧剩余的等待、判停、推理、整轮文本交接和首次语音合成。

| 会话 | 按轮次记录的等待时间（毫秒） | 完成轮数 |
|---|---|---:|
| A | 1,297 · 1,437 · 1,197 · 1,217 | 4 / 4 |
| B | 1,257 · 1,394 | 2 / 2 |

六轮共收到 **38 个音频块**，合计 **37.57 秒**回答音频。等待时间中位数为 **1,277 毫秒**，范围 **1,197–1,437 毫秒**。另做了一次打断测试，从计划插话的起点到首个匹配的打断事件用时 **1.296 秒**，当时模拟播放队列中仍有 **19.941 秒**的上轮回答。下一轮回答正常结束，音频长 **3.808 秒**。一次测试无法估计打断成功率。

实际浏览器通话还经过私有转发、网络传输和 225 毫秒的播放预缓冲。测试客户端模拟了播放确认，耳机里的实际起声时间没有测量。[逐轮记录](data/duplex.csv) · [打断记录](data/interrupt.json) · [计时客户端](repro/duplex_probe.py)

## 4　样本选择与局限

- **选样。** 6 条场景样音全部保留。110 条情绪候选按语言和档位各选一条，结合转写与试听检查人名、漏字、节奏和破音。全部请求中，中文 26 条、英语 26 条、日语 64 条。重试时调整过拼写、标点、措辞、表演标签和温度。样本量不平衡，也经过人工筛选，因此不能据此为语言表现排名或推算一次生成的成功率。
- **采样。** Top-p 为 0.9，top-k 为 30，温度为 0.76–0.965。情绪和场景请求的生成上限分别为 260 与 400 个 token。调试期间接口拒绝了随机种子参数，49 次 HTTP 400 和 1 次未计时的成功探测均未进入结果表。正式请求没有固定随机种子。
- **后期。** 成品裁去部分首尾静音，加入 4 毫秒淡入淡出及短留白，再做线性增益调整。按四倍过采样估算的峰值上限为 −2 dB。不同表演的目标响度有差异，可能影响对情绪强弱的判断。后期操作不计入模型推理耗时。[逐条增益、响度、峰值及成品校验值](data/clips.csv)
- **适用范围。** 本次只观察了一台共享主机、一种合成声线和一组短句。没有盲听评分，也没有对量化方式、并发吞吐、音色相似度、发音准确率或用户偏好做受控比较。

## 5　复算与复现

下载仓库后，仅用 Python 3.10 或更新版本即可复算计时表、重建 SVG 图和核验文件。基频分析与 WebSocket 测试的可选依赖见[数据说明](data/README.md)。

```bash
python repro/summarize.py
python repro/figures.py --check
python -m unittest discover -s tests
```

离线试听可直接在本地打开 [docs/index.html](docs/index.html)。重新实测请按[部署手册](deployment/README.md#zh)准备自己的授权音色。公开音频全部为合成成品，仓库只提供测试台词和表演提示，不含原始参考录音、参考文字、声音编码、私有通话、访问凭据或模型权重。静态播放器没有调用推理服务的接口。

### 原始资料

[Fish Audio Drama 3](https://huggingface.co/fishaudio/drama-3) · [Realtime1-Mini Thinker](https://huggingface.co/fishaudio/realtime1-mini-thinker) · [Realtime1-Mini ATD](https://huggingface.co/fishaudio/realtime1-mini-atd) · [SGLang-Omni 部署文档](https://github.com/sgl-project/sglang-omni/blob/11ba6aee21bac9d065613616d4c79da386bc6786/docs/cookbook/fishaudio_drama3.md) · [vLLM-Omni 原始双工配置](https://github.com/vllm-project/vllm-omni/blob/925abfd3437c9ddd07f80ee26f891f091f173a60/vllm_omni/deploy/fish_realtime_duplex_drama3.yaml) · [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B)

本报告为 Cuimao 独立实测。模型署名与公开音频的使用范围见 [NOTICE](NOTICE)。
