<p align="center">
  <img src="docs/assets/hero.svg" alt="SynthDive — trail 预设渲染出的波形" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <b>简体中文</b>
</p>

<h3 align="center">AI 可以直接操作的游戏音频制作引擎，也是一台可编程的 DAW</h3>

<p align="center">
  用 JSON 写下音符和音色，就能得到 WAV。<br>
  不需要图形界面，不需要 API 密钥，也不需要联网。
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="依赖：仅 NumPy" src="docs/assets/badges/deps.svg">
  <img alt="离线渲染" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#试听">试听</a> ·
  <a href="#30-秒出声">快速开始</a> ·
  <a href="#交给智能体">交给智能体</a> ·
  <a href="#内置内容">内置音源</a> ·
  <a href="#codex-与-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">参考手册</a>
</p>

---

## 试听

所有音频都是用 SynthDive 渲染这个仓库里的乐谱得到的。点击播放并打开声音。GitHub 的播放器默认静音。

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>退潮之钟</b><br>
一款游戏的村庄、野外、地下城与战斗音乐。 <a href="tidebell/README.md">文档</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>黑色城门</b><br>
用混声合唱和管弦乐写成的 Boss 战。 <a href="examples/choir/BATTLE.md">文档</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>靠窗的座位</b><br>
同一句钢琴乐句，分别从旋律与和声推敲。 <a href="examples/window_seat/score.py">乐谱</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>音效风格</b><br>
六个动作的卡通、写实、科幻版本。 <a href="examples/sfx_styles/README.md">文档</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>轨道 7 号</b><br>
同一批科幻装备的声音，两种演绎。 <a href="examples/orbit7/README.md">文档</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>电吉他演奏</b><br>
点弦、俯冲轰炸与完整乐队。 <a href="examples/guitar">乐谱与 TAB</a>
    </td>
  </tr>
</table>

音频所用录音的来源见 [CREDITS.md](docs/assets/demos/CREDITS.md)。

## 为什么选择 SynthDive

编程智能体读写的是文本。DAW 要用鼠标操作，生成式音频模型的结果又无法逐个音符修改。SynthDive 把整首曲子当作一份文本乐谱，所以智能体可以自己写谱，用数值代替耳朵来检查结果，只改第三小节的一个音再重新渲染。

| | 图形界面 DAW | 生成式音频模型 | SynthDive |
| --- | :---: | :---: | :---: |
| 智能体直接操作 | 困难 | 只能写提示词 | 乐谱 JSON 和命令行 |
| 只改一个音 | 可以 | 重新生成 | 可以 |
| 相同输入得到相同结果 | 取决于工程 | 无法保证 | 连随机种子都固定 |
| 用 git 管理修改记录 | 二进制工程文件 | 只有提示词 | 乐谱 diff |
| 音源署名 | 自行追踪 | 取决于服务条款 | 每次渲染自动判断 |
| 运行环境 | 桌面应用 | 云端 | 本地、离线 |

## 30 秒出声

需要 Python 3.10 或更高版本。由于包含内置音源，仓库大小约为 1.4 GB。

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

渲染一个音效和一段 8 小节的背景音乐。

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

命令会返回一行 JSON。智能体据此检查时长、音量、循环衔接处，以及是否需要署名。下面只摘录了部分字段。

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

修改 `--score-out` 保存的乐谱后重新渲染，只有改动的部分会变。

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

## 交给智能体

在 Codex、Claude Code 这类能使用 shell 的智能体中打开仓库，然后像下面这样提出需求。智能体会阅读 [AGENTS.md](AGENTS.md) 和[作曲指南](docs/composition/README.md)，然后自己写乐谱。

```text
请阅读这个仓库的 AGENTS.md，并用 SynthDive 完成工作。
为一座下雨的港口小镇写一段 16 小节循环的野外 BGM，
再用同样的素材做出获得道具、菜单确认、取消三个音效。
乐谱和决策记录请保存在 audio/ 目录下。
```

为智能体准备的内容：

- **作曲指南**：[直接写旋律与和弦进行](docs/composition/melody.md)、[各类场景的音乐惯例](docs/composition/scenes.md)、[按项目管理音频的指南](docs/composition/project-audio.md)
- **反馈记录**：把听过并修改的内容记在乐谱旁边，供下一次工作沿用的[流程](docs/composition/feedback.md)
- **机器可读的输出**：成功时在 stdout 输出一行 JSON，失败时返回退出码 1 并在 stderr 输出 JSON 错误
- **目录查询**：`synthdive list` 以 JSON 返回音色、预设、演奏法、音域和来源

指南和参考手册目前以韩语撰写。

## 乐谱就是工程文件

乐谱是一个事件数组，可以直接从标准输入渲染。

```sh
synthdive render - -o output/spark.wav <<'JSON'
{
  "kind": "sfx", "length": 0.5, "seed": 42, "peak_db": -3,
  "events": [
    {"voice": "triangle", "pitch": 320, "end_pitch": 960, "duration": 0.12},
    {"voice": "bell", "at": 0.08, "pitch": "E6", "duration": 0.42, "gain": 0.45, "pan": 0.2}
  ]
}
JSON
```

在 Python 中载入预设，只修改需要的事件。

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

以前在 DAW 里做的事，现在都在同一份乐谱里完成。

| 在 DAW 里做的事 | 在 SynthDive 里 |
| --- | --- |
| 在音轨上叠加乐器、键盘分区 | [声部预设](docs/reference.md#파트-프리셋)的层、音域和力度范围 |
| 插入效果器 | [声部效果](docs/reference.md#파트-이펙트)和 14 种吉他踏板 |
| 采样切片、调音、时间拉伸 | [WAV 采样器](docs/reference.md#wav-샘플러)的 `classic`、`loop`、`stretch` 模式 |
| 让循环素材匹配曲子的调和 BPM | `synthdive sample loop.wav --key Am --bpm 100` |
| 麦克风录音 | `synthdive record --seconds 3`（需要 FFmpeg） |
| 总输出电平 | `peak_db`、`soft_clip`、`room` |

## 内置内容

数量以 `synthdive list` 的结果为准。安装后即可全部使用。

| 音色 | BGM 预设 | 音效预设 | 生活录音 | 内置声部 |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **30** | **122** | **46** | **18** |

<details>
<summary><b>查看乐器与演奏法</b></summary>

| 分类 | 内容 |
| --- | --- |
| 电吉他 | 拨弦、鬼音、强力和弦、推弦、手掌闷音、震音拨弦、滑音、拨片泛音、双手点弦、摇把与俯冲轰炸、[完整乐队演奏](docs/reference.md#일렉기타-풀밴드-세션-재현) |
| 贝斯 | 指弹、拨片、Slap、Pop、鬼音、击弦、勾弦 |
| 弦乐 | 连奏、断奏、震音、揉弦、拨奏、跳弓，独奏与合奏 |
| 管乐 | 铜管与木管、连奏、花舌 |
| 键盘与槌击乐器 | 钢琴的踏板、离键声与刮奏，竖琴的刮奏、琶音与泛音，马林巴的滚奏与止音击奏 |
| 合唱与人声 | 分声部的混声合唱（pp、渐强渐弱、forte）、不同元音的发声、人声切片 |
| FM 合成器 | Yamaha DX7 的贝斯、电钢琴与铜管，TX81Z 的贝斯与鼓，Lately Bass 复刻版 |
| 打击乐 | 19 件套鼓组、定音鼓、音乐会大鼓、康加鼓、邦戈鼓、卡洪鼓、天巴鼓、铃鼓、沙锤、风铃 |
| 生活录音 | 门、开关、钥匙、抽屉等 46 种 [foley](docs/reference.md#생활-녹음-foley)，以及用噪声合成的风声与海浪 |
| 音效风格 | 同一个动作的三种质感：卡通、写实、科幻 |

各乐器的用法和演示命令见[参考手册](docs/reference.md)。

</details>

## Codex 与 OpenAI Sound

在连接了 Sound 的 Codex 中，SynthDive 可以把生成的录音做成能演奏的乐器。直接用自然语言提出需求即可。

```text
用 OpenAI Sound 分别生成卡林巴 E4 的弱、中、强三种力度，各两次，然后用 SynthDive 演奏。
```

智能体会先列出录制计划，用 Sound 逐个生成，再用保存下来的 WAV 生成采样器乐谱。

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# Codex 用 Sound 逐个生成计划中的录音并保存为 WAV
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

- **多重采样**：力度分层、轮换采样和演奏法都来自各自单独生成的录音。SynthDive 会实测每条录音的音高，校正音准和音量，剔除无声、音高不稳或重复的录音，再把其余的分配到键盘上。
- **旋律种子**：从一段生成的短独奏中提取音符和时值，再把主题交给其他乐器发展。参见[山坡小站示例](examples/sound_seed/README.md)。
- **前提**：Sound 是 Codex 的功能，需要 OpenAI 账号和订阅方案。`synthdive sound` 命令离线运行，只负责写出请求列表、读取已保存的 WAV，自身不会连接 Sound。
- **权利确认**：生成音源的使用条件以 OpenAI 的条款为准。SynthDive 不判断[自行载入文件的许可](docs/reference.md#음원-라이선스와-크레딧)。

完整流程见[用 OpenAI Sound 和 SynthDive 制作游戏音乐](docs/composition/openai-sound.md)，以及[卡林巴、闷音吉他和拨奏大提琴的示例](examples/sound_layers/README.md)。

另外还有一个可选安装的 Codex 技能，用于按项目登记并核对 Splice Sounds 的采样。

```sh
synthdive skill install splice
```

## 许可与署名

- **代码和文档**：[MIT](LICENSE)
- **产出**：渲染出的 WAV 和你写的乐谱归创作者所有，可以放进商业游戏发行。
- **内置音源**：遵循原作者的 CC0 或 CC BY 许可。没有附带非商业、相同方式共享或禁止演绎条件的音源。

使用了 CC BY 录音的渲染，报告中的 `attribution_required` 为 `true`，并在 WAV 旁生成包含署名文字的 `.credits.txt`。多个文件的署名可以用 `synthdive credits` 合并。全部来源见 [CREDITS.txt](synthdive/banks/CREDITS.txt)。

## 文档

| 文档 | 内容 |
| --- | --- |
| [参考手册](docs/reference.md) | 所有音色、演奏法、预设、采样器和乐谱规则 |
| [作曲指南](docs/composition/README.md) | 智能体接到作曲需求时的工作顺序 |
| [AGENTS.md](AGENTS.md) | 智能体在这个仓库中要遵守的规则 |

```sh
python3 -m unittest discover -s tests
```
