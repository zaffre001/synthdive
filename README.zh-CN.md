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
  智能体用 JSON 写出乐谱，SynthDive 把它渲染成 WAV。<br>
  在本地离线运行，不需要 API 密钥。
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="依赖：仅 NumPy" src="docs/assets/badges/deps.svg">
  <img alt="离线渲染" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#试听">试听</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#交给智能体">交给智能体</a> ·
  <a href="#内置音源">内置音源</a> ·
  <a href="#codex-与-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">参考手册</a>
</p>

---

SynthDive 是给 AI 用的 DAW。只靠提示词让编程智能体做音乐，得到的音频质量很低。使用生成式音频模型，会出现节拍对不上的地方，也很难逐个音符修改结果。SynthDive 就是为了解决这个问题而做的。它是面向智能体的游戏音频制作引擎，也是一台可编程的 DAW。智能体可以自己写乐谱，用数值分析结果，只修改想改的部分。

## 试听

先听一听用 SynthDive 做出的音乐和音效。下面的音频都是直接渲染这个仓库里的乐谱得到的。GitHub 的播放器默认静音，播放后请打开声音。

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>退潮之钟</b><br>
连续播放一款游戏里的村庄、野外、地下城和战斗音乐。<a href="tidebell/README.md">查看制作文档</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>黑色城门</b><br>
用混声合唱和管弦乐写成的首领战音乐。<a href="examples/choir/BATTLE.md">查看制作文档</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>靠窗的座位</b><br>
把一句钢琴乐句的旋律与和声分开打磨后完成的曲子。<a href="examples/window_seat/score.py">查看乐谱</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>音效风格</b><br>
同样的六个动作，分别用卡通、写实、科幻三种质感制作。<a href="examples/sfx_styles/README.md">查看制作文档</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>轨道 7 号</b><br>
同一套科幻设备的声音，用两种处理方式制作并对比。<a href="examples/orbit7/README.md">查看制作文档</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>电吉他演奏</b><br>
一段用到点弦和摇把技巧的吉他独奏，配上完整乐队的伴奏。<a href="examples/guitar">查看乐谱和 TAB</a>
    </td>
  </tr>
</table>

这些音频所用录音的来源，可以在 [CREDITS.md](docs/assets/demos/CREDITS.md) 中查看。

## 与现有方式的区别

用智能体制作游戏音频，大致有三种方式：让它操作图形界面的 DAW，交给生成式音频模型，或者让它用 SynthDive 写乐谱。这三种方式的区别如下。

| | 图形界面 DAW | 生成式音频模型 | SynthDive |
| --- | :---: | :---: | :---: |
| 智能体的操作方式 | 需要操作屏幕 | 只能写提示词 | 乐谱 JSON 和命令行 |
| 只修改一个音 | 可以 | 需要整体重新生成 | 可以 |
| 相同输入得到相同结果 | 取决于工程设置 | 无法保证 | 种子相同，结果就相同 |
| 用 git 管理修改历史 | 工程文件是二进制 | 只留下提示词 | 通过乐谱的 diff 查看 |
| 音源来源署名 | 需要自己追踪 | 遵循服务条款 | 每次渲染时自动判断 |
| 运行环境 | 桌面应用 | 云端 | 本地、离线 |

## 快速开始

最快的方法是让智能体来安装。把下面这一行粘贴到 Codex 或 Claude Code 这类能执行 shell 的智能体中。

```text
请阅读 https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md ，并按照其中的步骤安装 SynthDive。
```

智能体会按照 [INSTALL.md](INSTALL.md) 的步骤克隆仓库，把它安装到虚拟环境中，渲染一个音效来确认安装成功，然后告诉你安装位置和使用方法。

如果想自己安装，请按照下面的步骤操作。SynthDive 在 Python 3.10 及以上版本运行，只需要 NumPy 这一个依赖包。仓库里带有乐器录音，所以下载量约为 1.5 GB，安装后占用约 3 GB 磁盘空间。先克隆仓库并安装。

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

也可以从 PyPI 安装。这种方式只安装不到 1 MB 的引擎，合成音色可以立即使用。第二条命令会下载约 1.5 GB 的乐器录音。如果想少下载一些，可以省略这条命令，并在渲染命令后加上 `--fetch`，它只下载这次渲染需要的录音。

```sh
pip install synthdive
synthdive banks install --all
```

指南和示例不包含在 PyPI 的包里，请在本仓库中阅读。

安装完成后，试着做一个音效和一段 8 小节的背景音乐。

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

渲染结束后，结果信息会以一行 JSON 的形式输出。智能体根据这段输出来确认时长和音量是否合适、循环衔接是否平滑、是否需要署名。下面是渲染 `trail` 时的输出，这里只摘出了主要字段。

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

加上 `--score-out` 选项，渲染所用的乐谱会保存为 JSON 文件。在这个文件里只改想改的音，再重新渲染，就能得到只有那一部分发生变化的音频。

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

### 更新

想让智能体来更新，请粘贴下面这一行。

```text
请阅读 https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md ，并按照其中的步骤更新 SynthDive。
```

如果想自己更新，请使用与安装方式对应的命令。如果是克隆仓库安装的，请在仓库文件夹中运行。

```sh
git pull --ff-only
```

如果是从 PyPI 安装的，请运行下面的命令。第二条命令只下载缺少或有变化的录音。如果渲染时使用 `--fetch`，可以省略它。

```sh
pip install --upgrade synthdive
synthdive banks install --all
```

如果克隆的是某个版本标签，请按照 [INSTALL.md 中的更新步骤](INSTALL.md#updating-and-removing)操作。

## 交给智能体

SynthDive 的设计思路是把工作交给智能体，而不是由人逐条输入命令。在 Codex 或 Claude Code 这类能执行 shell 的智能体中打开这个仓库，用自然语言说明想要的声音即可。例如：

```text
请阅读这个仓库的 AGENTS.md，并用 SynthDive 完成工作。
为一座下雨的港口小镇写一段 16 小节循环的野外 BGM。
再用与 BGM 相配的音色，分别做出获得道具、菜单确认、取消三个音效。
把乐谱和工作记录保存在 audio/ 文件夹里。
```

收到请求后，智能体会阅读 [AGENTS.md](AGENTS.md) 和[作曲指南](docs/composition/README.md)，然后自己写出乐谱。智能体工作时需要的资料都已包含在仓库中。

- **作曲指南**：讲解[如何直接写旋律与和弦进行](docs/composition/melody.md)、[不同场景的音乐惯例](docs/composition/scenes.md)，以及[如何让一款游戏的声音保持一致](docs/composition/project-audio.md)。
- **反馈记录**：把听后修改的内容记在乐谱旁边，下一次工作就可以接着用。记录方法见[反馈流程](docs/composition/feedback.md)。
- **JSON 输出**：命令成功时，会把结果以一行 JSON 写到标准输出；失败时，会以退出码 1 结束，并把 JSON 格式的错误写到标准错误。因此智能体可以立刻读取结果，决定下一步做什么。
- **音色列表**：运行 `synthdive list`，可以用 JSON 查看可用的音色、预设、演奏法、音域和来源。

指南和参考手册目前以韩语撰写。

如果想让智能体在任何项目里都能自己找到并使用 SynthDive，请安装 SynthDive 技能。技能会告诉智能体什么时候使用 SynthDive、在哪里找到它、怎样检查渲染结果。如果 SynthDive 还没有安装，智能体会在安装前先征求你的同意。下面的命令会把技能安装到你选择的智能体中，例如 Claude Code、Codex 或 Cursor。

```sh
npx skills add https://github.com/zaffre001/synthdive/tree/main/skills/synthdive
```

在 Claude Code 中，也可以把它作为插件安装。

```text
/plugin marketplace add https://raw.githubusercontent.com/zaffre001/synthdive/main/.claude-plugin/marketplace.json
/plugin install synthdive@synthdive
```

两种方式都只下载技能文件夹。两条命令也都可以使用简写 `zaffre001/synthdive`，但那样会下载整个仓库，约 1.5 GB。

## 直接处理乐谱

在 SynthDive 中，乐谱就是工程文件。乐谱是一份 JSON，用事件列出在什么时间、用什么音色、发出什么音。也可以像下面这样不创建文件，直接从标准输入传入并渲染。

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

在 Python 中也可以完成同样的工作。下面的例子载入 `pursuit` 预设，只把踩镲的音量减半，然后渲染。

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

在 DAW 里用鼠标完成的工作，在 SynthDive 中通过乐谱的字段或命令来完成。常用工作的对应关系如下。

| 在 DAW 中的工作 | 在 SynthDive 中的做法 |
| --- | --- |
| 在一条音轨上叠加多件乐器，或划分键盘区域 | 在[声部预设](docs/reference.md#파트-프리셋)中为每一层指定音域和力度范围 |
| 添加效果器 | 使用[声部效果](docs/reference.md#파트-이펙트)和 14 种吉他踏板 |
| 对采样进行切片、调音、拉伸 | 使用 [WAV 采样器](docs/reference.md#wav-샘플러)的 `classic`、`loop`、`stretch` 模式 |
| 让循环素材匹配曲子的调和 BPM | 运行 `synthdive sample loop.wav --key Am --bpm 100` |
| 用麦克风录音 | 运行 `synthdive record --seconds 3`。需要 FFmpeg |
| 调整整体音量和混响 | 修改乐谱中的 `peak_db`、`soft_clip`、`room` |

乐谱还可以导出成供人阅读的五线谱。`engrave` 命令把乐谱 JSON 转成 [GNU LilyPond](https://lilypond.org) 源文件，如果安装了 LilyPond，还会生成 PDF。把乐谱交给演奏者，或者想用眼睛检查编曲时，可以使用这个命令。拍号、调号和段落名称的设置方法见[参考手册](docs/reference.md#사람이-읽는-악보로-내보내기)。

```sh
synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.pdf
```

也可以在 DAW 里继续制作。`daw` 命令把乐谱导出为 MIDI 文件、每条音轨一个分轨 WAV 和一份参考混音。任何 DAW 都能打开这个文件夹。用 `--daw` 指定 Ableton Live, Logic Pro, GarageBand, FL Studio, REAPER, Cubase, Studio One, Bitwig Studio 或 Pro Tools 之一，结果里还会列出在该 DAW 中导入的步骤。想让智能体用一条命令完成这些操作，可以用 `synthdive skill install daw` 安装 Codex 技能。详情见 [导出到 DAW](docs/reference.md#daw로-내보내기)。

```sh
synthdive daw output/trail.json -o output/trail-daw --daw ableton
```

## 内置音源

SynthDive 自带乐器录音和合成音色，安装后不需要另外准备音源，就可以直接开始写曲子。下面的数量以 `synthdive list` 的结果为准。

| 音色 | BGM 预设 | 音效预设 | 生活录音 | 内置声部 |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **36** | **122** | **46** | **18** |

<details>
<summary><b>查看全部内置乐器与演奏法</b></summary>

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
| 音效风格 | 把同一个动作做成卡通、写实、科幻三种质感的预设 |

每种乐器的用法和演示命令，可以在[参考手册](docs/reference.md)中查看。

</details>

## Codex 与 OpenAI Sound

如果 Codex 连接了 OpenAI Sound，就可以把 Sound 生成的录音做成能在 SynthDive 中演奏的乐器。需要内置音源里没有的乐器时，这个功能很有用。请像下面这样向 Codex 提出需求。

```text
用 OpenAI Sound 分别生成卡林巴 E4 的弱、中、强三种力度，各两次，然后用 SynthDive 演奏。
```

收到请求后，智能体分三步工作。首先制定计划，确定要生成哪些音、各生成几次。然后按照计划，用 Sound 逐个生成录音。最后分析保存下来的 WAV，把它们做成可以演奏的乐谱。

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# 在这一步，Codex 用 Sound 逐个生成计划中的录音，并保存为 WAV
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

用这种方式可以做的事情，以及需要了解的事项如下。

- **制作多重采样乐器**：把同一个音用不同的力度和演奏法多次生成，演奏时就会选用与力度相符的录音，重复同一个音时也会轮流播放不同的录音。SynthDive 会测量每段录音的音高来校正音准和音量，并排除无声、音高不稳定或重复的录音。
- **改编生成的旋律**：从 Sound 生成的一小段独奏中提取音高和节奏，就可以把这段旋律改编给其他乐器。具体过程见[山坡上的小站示例](examples/sound_seed/README.md)。
- **需要的账号**：Sound 是 Codex 的功能，因此需要 OpenAI 账号和订阅方案。`synthdive sound` 命令本身离线运行。它只生成请求列表、读取已保存的 WAV，不会直接连接 Sound。
- **使用条件**：用 Sound 生成的音频，需要按照 OpenAI 的条款使用。SynthDive 只判断内置音源的来源，所以[自行导入的文件的许可](docs/reference.md#음원-라이선스와-크레딧)需要使用者自己确认。

详细步骤见指南《[用 OpenAI Sound 和 SynthDive 制作游戏音乐](docs/composition/openai-sound.md)》，也可以跟着[卡林巴、闷音吉他、拨奏大提琴的示例](examples/sound_layers/README.md)动手试一试。

如果使用从 Splice Sounds 获取的采样，还可以另外安装一个 Codex 技能，它会按项目登记并验证采样和许可证书。

```sh
synthdive skill install splice
```

## 许可与署名

SynthDive 的代码和文档以 [MIT 许可](LICENSE)发布。成果和内置音源适用以下条件。

- **成果**：用 SynthDive 渲染的 WAV 和自己写的乐谱，归制作者所有。可以放进商业游戏中发行。
- **内置音源**：内置录音不适用 MIT 许可，而是遵循原作者指定的 CC0 或 CC BY 许可。没有任何录音带有非商业性使用、相同方式共享或禁止演绎的条件。

发行使用了 CC BY 录音的音频时，必须标明来源。SynthDive 每次渲染时都会检查是否用到了需要署名的录音，并通过 `attribution_required` 的值告知。需要署名时，它会在 WAV 旁边生成一个写有署名文字的 `.credits.txt` 文件。如果有多个音频，可以用 `synthdive credits` 命令把署名文字合并成一份。内置音源的全部来源整理在 [CREDITS.txt](synthdive/banks/CREDITS.txt) 中。

## 文档

更详细的内容可以在下面的文档中查看。

| 文档 | 内容 |
| --- | --- |
| [参考手册](docs/reference.md) | 说明全部音色与演奏法、预设、采样器和乐谱规则 |
| [作曲指南](docs/composition/README.md) | 说明智能体接到作曲请求时遵循的工作顺序 |
| [AGENTS.md](AGENTS.md) | 列出智能体在这个仓库中需要遵守的规则 |

用下面的命令运行测试。

```sh
python3 -m unittest discover -s tests
```
