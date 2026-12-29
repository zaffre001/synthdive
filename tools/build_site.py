"""Build the GitHub Pages site in docs/: four language pages, llms.txt, sitemap.xml and video posters.

The pages share docs/site.css and docs/site.js, which are written by hand. Posters need FFmpeg.

Run from the repository root: python3 -m tools.build_site
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.build_hero import levels

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = "https://zaffre001.github.io/synthdive/"
REPO = "https://github.com/zaffre001/synthdive"
RAW = "https://raw.githubusercontent.com/zaffre001/synthdive/main/"
INSTALL = RAW + "INSTALL.md"
CLIPS = (("tidebell", "tidebell/README.md"), ("black-gate", "examples/choir/BATTLE.md"),
         ("window-seat", "examples/window_seat/score.py"), ("sfx-styles", "examples/sfx_styles/README.md"),
         ("orbit7", "examples/orbit7/README.md"), ("guitar", "examples/guitar"))
COUNT_KEYS = ("voices", "bgm", "sfx", "foley", "parts")

MANUAL = """git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e ."""
PIP = """pip install synthdive
synthdive banks install --all"""
TRY = """synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json"""
RESULT = """{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}"""
RERENDER = "synthdive render output/trail.json -o output/trail-v2.wav"

PAGES = (
    {
        "lang": "en", "path": "", "locale": "en_US", "name": "English", "readme": "README.md",
        "title": "SynthDive — game audio engine and programmable DAW for AI agents",
        "description": "SynthDive lets coding agents like Claude Code and Codex make game music and sound "
                       "effects. The agent writes a JSON score and SynthDive renders it to WAV offline.",
        "tagline": "A game audio engine that AI can operate directly, and a programmable DAW",
        "lede": ("The agent writes a score as JSON and SynthDive renders it to WAV.",
                 "It runs locally and offline, with no API key."),
        "nav": ("Listen", "Compare", "Quick start", "Sounds", "Docs"),
        "prompt_label": "Paste this line into Codex or Claude Code to install it.",
        "prompt": f"Read {INSTALL} and follow it to install SynthDive.",
        "copy": ("Copy", "Copied"),
        "cta": ("View on GitHub", "Listen to the demos"),
        "chips": ("MIT license", "Python 3.10+", "NumPy only", "Offline rendering"),
        "wave": "Waveform of the rendered trail preset",
        "intro": "SynthDive is a DAW that AI uses. If you ask a coding agent for music with a prompt alone, you get "
                 "low-quality audio. If you use a generative audio model, parts of the result drift off tempo and "
                 "it is hard to fix individual notes. SynthDive was built to solve this problem. It is a game audio "
                 "engine for agents and a programmable DAW, in which the agent writes the score itself, analyzes "
                 "the result in numbers and changes only the part it wants.",
        "listen": ("Listen", "Start by listening to music and sound effects made with SynthDive. Every clip below "
                             "was rendered as is from a score in the repository."),
        "clips": (
            ("Tidebell", "The village, field, dungeon and battle themes of one game, played in sequence.",
             "Read the production notes"),
            ("The Black Gate", "Boss battle music written for SATB choir and orchestra.",
             "Read the production notes"),
            ("Window Seat", "A piano piece finished by revising the melody and the harmony of one phrase "
                            "separately.", "See the score"),
            ("SFX styles", "The same six actions, each made in a cartoon, a realistic and a sci-fi texture.",
             "Read the production notes"),
            ("Orbit 7", "The sounds of the same sci-fi equipment, made in two treatments for comparison.",
             "Read the production notes"),
            ("Electric guitar session", "A guitar solo with tapping and whammy bar techniques, played over a "
                                        "full band.", "See the scores and TAB"),
        ),
        "credits": "The sources of the recordings used in these clips are listed in "
                   "[CREDITS.md](docs/assets/demos/CREDITS.md).",
        "compare": ("How it differs from existing options",
                    "There are broadly three ways to make game audio with an agent. You can have it operate a GUI "
                    "DAW, leave the work to a generative audio model, or have it write scores for SynthDive. The "
                    "three differ as follows."),
        "table": (
            ("", "GUI DAW", "Generative audio model", "SynthDive"),
            ("How the agent works with it", "Needs screen control", "Prompt only", "Score JSON and CLI"),
            ("Changing a single note", "Possible", "Regenerates everything", "Possible"),
            ("Same input, same output", "Depends on project settings", "Not guaranteed",
             "Always, for the same seed"),
            ("Tracking changes in git", "Project file is binary", "Only the prompt remains",
             "Shown as a score diff"),
            ("Source attribution", "Tracked by hand", "Follows the service's terms", "Detected on every render"),
            ("Where it runs", "Desktop app", "Cloud", "Local, offline"),
        ),
        "pip": (
            'You can also install it from PyPI. That installs the engine alone, which is under 1 MB, and the synthesized voices work right away. The second command downloads the instrument recordings, about 1.5 GB. To download less, leave it out and add `--fetch` to a render, which downloads only the recordings that render needs.',
            'The guides and examples are not part of the PyPI package. Read them in the GitHub repository.',
        ),
        "start": (
            "Quick start",
            "The fastest way is to let your agent install it. Paste the line below into an agent that can run a "
            "shell, such as Codex or Claude Code.",
            "The agent follows [INSTALL.md](INSTALL.md). It clones the repository, installs it into a virtual "
            "environment, renders one sound effect to confirm the install, and then tells you where it is "
            "installed and how to use it.",
            "To install it by hand, follow the steps below. SynthDive runs on Python 3.10 or later, and NumPy is "
            "the only package it needs. The instrument recordings come with it, so the download is about 1.5 GB "
            "and the install uses about 3 GB of disk. First, clone the repository and install it.",
            "Once it is installed, make one sound effect and eight bars of background music.",
            "When a render finishes, SynthDive prints information about the result as one line of JSON. The "
            "agent reads this output to check that the length and level are right, that the loop joins smoothly "
            "and whether attribution is required. Below are the main fields from the output of the `trail` "
            "render.",
            "With the `--score-out` option, the score used for the render is saved as a JSON file. If you change "
            "only the notes you want in that file and render it again, you get audio in which only those parts "
            "differ.",
        ),
        "sounds": ("Built-in sounds",
                   "SynthDive comes with instrument recordings and synthesized voices, so you can write a piece "
                   "right after installation without any other sound library. The counts below are from "
                   "`synthdive list`.",
                   "Every instrument and articulation is listed in the [README](README.md#built-in-sounds)."),
        "counts": ("Voices", "BGM presets", "SFX presets", "Foley recordings", "Built-in parts"),
        "license": (
            "License and credits",
            "The code and documentation of SynthDive are released under the [MIT license](LICENSE). The "
            "following conditions apply to what you make and to the built-in sounds.",
            "**Your output**: the WAVs you render with SynthDive and the scores you write are yours. You may "
            "ship them in a commercial game.",
            "**Built-in sounds**: the built-in recordings are not under the MIT license. They follow the CC0 or "
            "CC BY license chosen by their original authors. No recording carries a non-commercial, share-alike "
            "or no-derivatives condition.",
            "When you distribute audio that uses a CC BY recording, you must credit the source. On every render "
            "SynthDive checks whether a recording that needs credit was used and reports it as "
            "`attribution_required`, and when it is needed it writes a `.credits.txt` file with the attribution "
            "text next to the WAV. If you have many files, the `synthdive credits` command combines their "
            "attribution text into one. All sources of the built-in sounds are listed in "
            "[CREDITS.txt](synthdive/banks/CREDITS.txt).",
        ),
        "docs": (
            "Docs", "The documents below cover everything in more detail.",
            ("[README](README.md)", "Describes working with scores, the built-in sounds and the OpenAI Sound "
                                    "workflow in more detail"),
            ("[INSTALL.md](INSTALL.md)", "Holds the install steps an agent follows"),
            ("[Reference](docs/reference.en.md)", "Explains every voice and articulation, the presets, the sampler "
                                                  "and the score rules"),
            ("[Composition guide](docs/composition/README.en.md)", "Explains the order of work an agent follows "
                                                                "when asked for a piece"),
            ("[AGENTS.md](AGENTS.en.md)", "Holds the rules an agent must follow in the repository"),
        ),
        "korean": "The AGENTS.md that agents load is written in Korean. The link above opens its English edition.",
        "footer": "The code and documentation are under the MIT license. The built-in recordings are CC0 or CC BY.",
        "releases": "Releases",
    },
    {
        "lang": "ko", "path": "ko/", "locale": "ko_KR", "name": "한국어", "readme": "README.ko.md",
        "title": "SynthDive — AI 에이전트용 게임 오디오 엔진, 프로그래밍 가능한 DAW",
        "description": "SynthDive는 Claude Code, Codex 같은 코딩 에이전트가 게임 음악과 효과음을 만들 수 있게 하는 "
                       "엔진입니다. 에이전트가 악보를 JSON으로 쓰면 로컬에서 오프라인으로 WAV를 렌더합니다.",
        "tagline": "AI가 직접 다룰 수 있는 게임 오디오 제작 엔진이자 프로그래밍 가능한 DAW",
        "lede": ("에이전트가 악보를 JSON으로 쓰면 SynthDive가 WAV로 렌더합니다.",
                 "로컬에서 오프라인으로 실행되며 API 키가 필요 없습니다."),
        "nav": ("들어 보기", "비교", "빠른 시작", "내장 음원", "문서"),
        "prompt_label": "Codex나 Claude Code에 아래 한 줄을 붙여 넣으면 설치됩니다.",
        "prompt": f"{INSTALL} 를 읽고 그대로 따라서 SynthDive를 설치해 줘.",
        "copy": ("복사", "복사됨"),
        "cta": ("GitHub에서 보기", "데모 듣기"),
        "chips": ("MIT 라이선스", "Python 3.10+", "의존성은 NumPy뿐", "오프라인 렌더"),
        "wave": "trail 프리셋을 렌더한 파형",
        "intro": "SynthDive는 AI가 사용하는 DAW입니다. 코딩 에이전트에게 프롬프트만으로 음악을 요청하면 품질이 낮은 "
                 "음원이 나옵니다. 생성형 오디오 모델을 쓰면 템포가 어긋나는 구간이 생기거나, 결과에서 음 하나하나를 "
                 "고치기 어렵습니다. SynthDive는 이 문제를 해결하기 위해 만든 에이전트용 게임 오디오 제작 엔진이자 "
                 "프로그래밍 가능한 DAW입니다. 에이전트가 직접 악보를 쓰고, 결과를 수치로 분석하고, 원하는 부분만 "
                 "수정할 수 있습니다.",
        "listen": ("들어 보기", "SynthDive로 만든 음악과 효과음을 먼저 들어 보세요. 아래 음원은 모두 저장소에 있는 "
                               "악보를 그대로 렌더한 것입니다."),
        "clips": (
            ("썰물의 종", "게임 한 편에 들어가는 마을, 필드, 던전, 전투 음악을 이어서 들려줍니다.", "제작 문서 보기"),
            ("검은 성문", "혼성 합창과 관현악으로 쓴 보스전 음악입니다.", "제작 문서 보기"),
            ("창가 한 자리", "피아노 한 구절의 선율과 화성을 따로 다듬어 완성한 곡입니다.", "악보 보기"),
            ("효과음 스타일", "같은 여섯 가지 동작을 카툰, 실사, SF 질감으로 각각 만들었습니다.", "제작 문서 보기"),
            ("궤도 7호", "같은 SF 장비의 소리를 두 가지 연출로 만들어 비교합니다.", "제작 문서 보기"),
            ("일렉기타 세션", "태핑과 트레몰로 암 주법이 들어간 기타 솔로를 풀밴드 반주와 함께 연주합니다.",
             "악보와 TAB 보기"),
        ),
        "credits": "이 음원들에 사용된 녹음의 출처는 [CREDITS.md](docs/assets/demos/CREDITS.md)에서 확인할 수 "
                   "있습니다.",
        "compare": ("기존 방법과 무엇이 다른가",
                    "에이전트로 게임 오디오를 만드는 방법은 크게 세 가지입니다. GUI DAW를 조작하게 하거나, 생성형 "
                    "오디오 모델에 맡기거나, SynthDive로 악보를 쓰게 하는 것입니다. 세 방법은 다음과 같이 다릅니다."),
        "table": (
            ("", "GUI DAW", "생성형 오디오 모델", "SynthDive"),
            ("에이전트가 다루는 방식", "화면 조작이 필요함", "프롬프트만 가능", "악보 JSON과 CLI"),
            ("음 하나만 수정", "가능", "전체를 다시 생성", "가능"),
            ("같은 입력에 같은 결과", "프로젝트 설정에 따라 다름", "보장되지 않음", "시드가 같으면 항상 같음"),
            ("git으로 변경 이력 관리", "프로젝트 파일이 바이너리", "프롬프트만 남음", "악보의 diff로 확인"),
            ("음원 출처 표기", "직접 추적해야 함", "서비스 약관을 따름", "렌더할 때마다 자동 판별"),
            ("실행 환경", "데스크톱 앱", "클라우드", "로컬, 오프라인"),
        ),
        "pip": (
            'PyPI에서 설치할 수도 있습니다. 이 방법은 1MB가 안 되는 엔진만 설치하며, 합성 음색은 바로 쓸 수 있습니다. 두 번째 명령은 약 1.5GB인 악기 녹음을 내려받습니다. 덜 받으려면 이 명령을 생략하고 렌더 명령에 `--fetch`를 붙이세요. 그 렌더에 필요한 녹음만 내려받습니다.',
            '가이드와 예제는 PyPI 패키지에 들어 있지 않습니다. GitHub 저장소에서 읽으세요.',
        ),
        "start": (
            "빠른 시작",
            "가장 빠른 방법은 에이전트에게 설치를 맡기는 것입니다. Codex나 Claude Code처럼 셸을 실행할 수 있는 "
            "에이전트에 아래 한 줄을 붙여 넣으세요.",
            "에이전트는 [INSTALL.md](INSTALL.md)의 절차에 따라 저장소를 받고, 가상 환경에 설치하고, 효과음 하나를 "
            "렌더해 설치를 확인한 뒤 설치 위치와 사용법을 알려 줍니다.",
            "직접 설치하려면 아래 순서를 따르세요. SynthDive는 Python 3.10 이상에서 실행되며, 필요한 패키지는 "
            "NumPy뿐입니다. 악기 녹음이 함께 들어 있어 약 1.5GB를 내려받으며, 설치 후에는 디스크를 약 3GB "
            "사용합니다. 먼저 저장소를 받아 설치합니다.",
            "설치가 끝나면 효과음 하나와 8마디 길이의 배경음악을 만들어 봅니다.",
            "렌더가 끝나면 결과 정보가 JSON 한 줄로 출력됩니다. 에이전트는 이 출력을 보고 길이와 음량이 맞는지, "
            "루프가 매끄럽게 이어지는지, 출처 표기가 필요한지를 확인합니다. 아래는 `trail`을 렌더했을 때의 "
            "출력에서 주요 항목만 추린 것입니다.",
            "`--score-out` 옵션을 주면 렌더에 쓰인 악보가 JSON 파일로 저장됩니다. 이 파일에서 원하는 음만 고친 뒤 "
            "다시 렌더하면, 고친 부분만 달라진 음원을 얻을 수 있습니다.",
        ),
        "sounds": ("내장 음원",
                   "SynthDive에는 악기 녹음과 합성 음색이 함께 들어 있어, 설치만 하면 별도의 음원 없이 바로 곡을 "
                   "만들 수 있습니다. 아래 수치는 `synthdive list`로 확인한 것입니다.",
                   "모든 악기와 주법은 [README](README.ko.md#내장-음원)에 정리되어 있습니다."),
        "counts": ("음색", "배경음악 프리셋", "효과음 프리셋", "생활 녹음", "내장 파트"),
        "license": (
            "라이선스와 크레딧",
            "SynthDive의 코드와 문서는 [MIT 라이선스](LICENSE)로 공개되어 있습니다. 결과물과 내장 음원에는 다음 "
            "조건이 적용됩니다.",
            "**결과물**: SynthDive로 렌더한 WAV와 직접 쓴 악보는 만든 사람의 것입니다. 상업용 게임에 넣어 "
            "배포해도 됩니다.",
            "**내장 음원**: 내장 녹음은 MIT 라이선스가 아니라 원저작자가 정한 CC0 또는 CC BY 라이선스를 따릅니다. "
            "비상업, 동일조건변경허락, 변경금지 조건이 붙은 녹음은 없습니다.",
            "CC BY 녹음을 사용한 음원을 배포할 때는 출처를 표기해야 합니다. SynthDive는 렌더할 때마다 표기가 필요한 "
            "녹음이 쓰였는지 확인해 `attribution_required` 값으로 알려 주고, 필요한 경우 표기 문구를 담은 "
            "`.credits.txt` 파일을 WAV 옆에 만듭니다. 음원이 여러 개라면 `synthdive credits` 명령으로 표기 "
            "문구를 하나로 합칠 수 있습니다. 내장 음원의 전체 출처는 "
            "[CREDITS.txt](synthdive/banks/CREDITS.txt)에 정리되어 있습니다.",
        ),
        "docs": (
            "문서", "더 자세한 내용은 아래 문서에서 확인할 수 있습니다.",
            ("[README](README.ko.md)", "악보 다루기, 내장 음원, OpenAI Sound 연동을 더 자세히 설명합니다"),
            ("[INSTALL.md](INSTALL.md)", "에이전트가 따르는 설치 절차를 담고 있습니다"),
            ("[레퍼런스](docs/reference.md)", "모든 음색과 주법, 프리셋, 샘플러, 악보 규칙을 설명합니다"),
            ("[작곡 가이드](docs/composition/README.md)", "에이전트가 곡을 의뢰받았을 때 따르는 작업 순서를 "
                                                        "설명합니다"),
            ("[AGENTS.md](AGENTS.md)", "에이전트가 저장소에서 지켜야 할 규칙을 담고 있습니다"),
        ),
        "korean": "",
        "footer": "코드와 문서는 MIT 라이선스이며, 내장 녹음은 CC0 또는 CC BY 라이선스입니다.",
        "releases": "릴리스",
    },
    {
        "lang": "ja", "path": "ja/", "locale": "ja_JP", "name": "日本語", "readme": "README.ja.md",
        "title": "SynthDive — AI エージェント向けゲームオーディオエンジン、プログラム可能な DAW",
        "description": "SynthDive は、Claude Code や Codex などのコーディングエージェントがゲーム音楽と効果音を"
                       "作れるようにするエンジンです。エージェントが楽譜を JSON で書くと、ローカルでオフラインのまま "
                       "WAV にレンダリングします。",
        "tagline": "AI が直接扱えるゲームオーディオ制作エンジン、そしてプログラム可能な DAW",
        "lede": ("エージェントが楽譜を JSON で書くと、SynthDive が WAV にレンダリングします。",
                 "ローカルでオフラインのまま動作し、API キーは不要です。"),
        "nav": ("聴いてみる", "比較", "クイックスタート", "内蔵音源", "ドキュメント"),
        "prompt_label": "Codex や Claude Code に次の 1 行を貼り付けると、インストールできます。",
        "prompt": f"{INSTALL} を読んで、その手順どおりに SynthDive をインストールしてください。",
        "copy": ("コピー", "コピーしました"),
        "cta": ("GitHub で見る", "デモを聴く"),
        "chips": ("MIT ライセンス", "Python 3.10+", "依存は NumPy のみ", "オフラインレンダリング"),
        "wave": "trail プリセットをレンダリングした波形",
        "intro": "SynthDive は AI が使う DAW です。コーディングエージェントにプロンプトだけで音楽を頼むと、品質の低い"
                 "音源になります。生成系オーディオモデルを使うと、テンポがずれる箇所が出たり、結果を 1 音ずつ直すことが"
                 "難しかったりします。SynthDive はこの問題を解決するために作られた、エージェント向けのゲームオーディオ"
                 "制作エンジンであり、プログラム可能な DAW です。エージェントが自分で楽譜を書き、結果を数値で分析し、"
                 "直したい部分だけを修正できます。",
        "listen": ("聴いてみる", "まず、SynthDive で作った音楽と効果音を聴いてみてください。以下の音源はすべて、"
                                 "リポジトリにある楽譜をそのままレンダリングしたものです。"),
        "clips": (
            ("引き潮の鐘", "1 本のゲームに入る村、フィールド、ダンジョン、戦闘の音楽を続けて再生します。",
             "制作ドキュメントを見る"),
            ("黒い城門", "混声合唱と管弦楽で書いたボス戦の音楽です。", "制作ドキュメントを見る"),
            ("窓際の席", "ピアノの 1 フレーズの旋律と和声を別々に推敲して仕上げた曲です。", "楽譜を見る"),
            ("効果音スタイル", "同じ 6 つの動作を、カートゥーン、リアル、SF の質感でそれぞれ作りました。",
             "制作ドキュメントを見る"),
            ("軌道 7 号", "同じ SF 機器の音を 2 通りの演出で作り、比較します。", "制作ドキュメントを見る"),
            ("エレキギターのセッション", "タッピングとトレモロアームの奏法を使ったギターソロを、フルバンドの伴奏と"
                                         "ともに演奏します。", "楽譜と TAB を見る"),
        ),
        "credits": "これらの音源に使われている録音の出典は、[CREDITS.md](docs/assets/demos/CREDITS.md) で"
                   "確認できます。",
        "compare": ("既存の方法との違い",
                    "エージェントでゲームオーディオを作る方法は、大きく分けて 3 つあります。GUI の DAW を操作させる方法、"
                    "生成系オーディオモデルに任せる方法、SynthDive で楽譜を書かせる方法です。この 3 つには次のような"
                    "違いがあります。"),
        "table": (
            ("", "GUI DAW", "生成系オーディオモデル", "SynthDive"),
            ("エージェントの扱い方", "画面操作が必要", "プロンプトのみ", "楽譜 JSON と CLI"),
            ("1 音だけ修正する", "可能", "全体を再生成", "可能"),
            ("同じ入力で同じ結果", "プロジェクト設定による", "保証されない", "シードが同じなら常に同じ"),
            ("git で変更履歴を管理", "プロジェクトファイルがバイナリ", "プロンプトしか残らない", "楽譜の diff で確認"),
            ("音源の出典表記", "自分で追跡する", "サービスの規約に従う", "レンダリングのたびに自動判定"),
            ("実行環境", "デスクトップアプリ", "クラウド", "ローカル、オフライン"),
        ),
        "pip": (
            'PyPI からインストールすることもできます。この方法では 1 MB 未満のエンジンだけをインストールし、合成音色はすぐに使えます。2 つ目のコマンドは、約 1.5 GB の楽器の録音をダウンロードします。ダウンロードを減らしたい場合は、このコマンドを省略して、レンダリングのコマンドに `--fetch` を付けてください。そのレンダリングに必要な録音だけをダウンロードします。',
            'ガイドとサンプルは PyPI のパッケージに含まれていません。GitHub のリポジトリで読んでください。',
        ),
        "start": (
            "クイックスタート",
            "いちばん早い方法は、エージェントにインストールを任せることです。Codex や Claude Code のようにシェルを"
            "実行できるエージェントに、次の 1 行を貼り付けてください。",
            "エージェントは [INSTALL.md](INSTALL.md) の手順に沿ってリポジトリを取得し、仮想環境にインストールし、"
            "効果音を 1 つレンダリングしてインストールを確認したあと、インストール先と使い方を知らせます。",
            "自分でインストールする場合は、以下の手順に従ってください。SynthDive は Python 3.10 以上で動作し、"
            "必要なパッケージは NumPy だけです。楽器の録音が同梱されているため、ダウンロードは約 1.5 GB で、"
            "インストール後は約 3 GB のディスクを使用します。まずリポジトリを取得してインストールします。",
            "インストールが終わったら、効果音を 1 つと 8 小節の BGM を作ってみます。",
            "レンダリングが終わると、結果の情報が 1 行の JSON で出力されます。エージェントはこの出力を見て、長さと"
            "音量が合っているか、ループが滑らかにつながるか、出典表記が必要かを確認します。以下は `trail` を"
            "レンダリングしたときの出力から、主な項目だけを抜き出したものです。",
            "`--score-out` オプションを付けると、レンダリングに使われた楽譜が JSON ファイルとして保存されます。"
            "このファイルで直したい音だけを書き換えてからもう一度レンダリングすると、その部分だけが変わった音源が"
            "得られます。",
        ),
        "sounds": ("内蔵音源",
                   "SynthDive には楽器の録音と合成音色が同梱されているので、インストールするだけで、ほかの音源を"
                   "用意しなくてもすぐに曲を作れます。以下の数は `synthdive list` で確認したものです。",
                   "すべての楽器と奏法は [README](README.ja.md#内蔵音源) にまとめてあります。"),
        "counts": ("音色", "BGM プリセット", "効果音プリセット", "生活音の録音", "内蔵パート"),
        "license": (
            "ライセンスとクレジット",
            "SynthDive のコードとドキュメントは、[MIT ライセンス](LICENSE)で公開されています。成果物と内蔵音源には、"
            "次の条件が適用されます。",
            "**成果物**: SynthDive でレンダリングした WAV と自分で書いた楽譜は、作った人のものです。商用ゲームに"
            "入れて配布してもかまいません。",
            "**内蔵音源**: 内蔵の録音は MIT ライセンスではなく、原作者が定めた CC0 または CC BY ライセンスに"
            "従います。非営利、継承、改変禁止の条件が付いた録音はありません。",
            "CC BY の録音を使った音源を配布するときは、出典を表記する必要があります。SynthDive はレンダリングの"
            "たびに、表記が必要な録音が使われたかどうかを確認して `attribution_required` の値で知らせ、必要な場合は"
            "表記文を収めた `.credits.txt` ファイルを WAV の隣に作ります。音源が複数ある場合は、"
            "`synthdive credits` コマンドで表記文を 1 つにまとめられます。内蔵音源のすべての出典は、"
            "[CREDITS.txt](synthdive/banks/CREDITS.txt) にまとめてあります。",
        ),
        "docs": (
            "ドキュメント", "さらに詳しい内容は、以下のドキュメントで確認できます。",
            ("[README](README.ja.md)", "楽譜の扱い方、内蔵音源、OpenAI Sound との連携をさらに詳しく説明しています"),
            ("[INSTALL.md](INSTALL.md)", "エージェントが従うインストール手順を収めています"),
            ("[リファレンス](docs/reference.md)", "すべての音色と奏法、プリセット、サンプラー、楽譜のルールを"
                                                  "説明しています"),
            ("[作曲ガイド](docs/composition/README.md)", "エージェントが曲を依頼されたときに従う作業の順序を"
                                                         "説明しています"),
            ("[AGENTS.md](AGENTS.md)", "エージェントがリポジトリで守るべきルールを収めています"),
        ),
        "korean": "ガイドとリファレンスは現在、韓国語で書かれています。",
        "footer": "コードとドキュメントは MIT ライセンス、内蔵の録音は CC0 または CC BY ライセンスです。",
        "releases": "リリース",
    },
    {
        "lang": "zh-Hans", "path": "zh-cn/", "locale": "zh_CN", "name": "简体中文", "readme": "README.zh-CN.md",
        "title": "SynthDive — 面向 AI 智能体的游戏音频引擎，可编程的 DAW",
        "description": "SynthDive 让 Claude Code、Codex 等编程智能体制作游戏音乐和音效。智能体用 JSON 写出乐谱，"
                       "SynthDive 在本地离线渲染成 WAV。",
        "tagline": "AI 可以直接操作的游戏音频制作引擎，也是一台可编程的 DAW",
        "lede": ("智能体用 JSON 写出乐谱，SynthDive 把它渲染成 WAV。", "在本地离线运行，不需要 API 密钥。"),
        "nav": ("试听", "对比", "快速开始", "内置音源", "文档"),
        "prompt_label": "把下面这一行粘贴到 Codex 或 Claude Code 中，即可安装。",
        "prompt": f"请阅读 {INSTALL} ，并按照其中的步骤安装 SynthDive。",
        "copy": ("复制", "已复制"),
        "cta": ("在 GitHub 上查看", "试听示例"),
        "chips": ("MIT 许可", "Python 3.10+", "仅依赖 NumPy", "离线渲染"),
        "wave": "trail 预设渲染出的波形",
        "intro": "SynthDive 是给 AI 用的 DAW。只靠提示词让编程智能体做音乐，得到的音频质量很低。使用生成式音频模型，"
                 "会出现节拍对不上的地方，也很难逐个音符修改结果。SynthDive 就是为了解决这个问题而做的。它是面向"
                 "智能体的游戏音频制作引擎，也是一台可编程的 DAW。智能体可以自己写乐谱，用数值分析结果，只修改想改的"
                 "部分。",
        "listen": ("试听", "先听一听用 SynthDive 做出的音乐和音效。下面的音频都是直接渲染仓库里的乐谱得到的。"),
        "clips": (
            ("退潮之钟", "连续播放一款游戏里的村庄、野外、地下城和战斗音乐。", "查看制作文档"),
            ("黑色城门", "用混声合唱和管弦乐写成的首领战音乐。", "查看制作文档"),
            ("靠窗的座位", "把一句钢琴乐句的旋律与和声分开打磨后完成的曲子。", "查看乐谱"),
            ("音效风格", "同样的六个动作，分别用卡通、写实、科幻三种质感制作。", "查看制作文档"),
            ("轨道 7 号", "同一套科幻设备的声音，用两种处理方式制作并对比。", "查看制作文档"),
            ("电吉他演奏", "一段用到点弦和摇把技巧的吉他独奏，配上完整乐队的伴奏。", "查看乐谱和 TAB"),
        ),
        "credits": "这些音频所用录音的来源，可以在 [CREDITS.md](docs/assets/demos/CREDITS.md) 中查看。",
        "compare": ("与现有方式的区别",
                    "用智能体制作游戏音频，大致有三种方式：让它操作图形界面的 DAW，交给生成式音频模型，或者让它用 "
                    "SynthDive 写乐谱。这三种方式的区别如下。"),
        "table": (
            ("", "图形界面 DAW", "生成式音频模型", "SynthDive"),
            ("智能体的操作方式", "需要操作屏幕", "只能写提示词", "乐谱 JSON 和命令行"),
            ("只修改一个音", "可以", "需要整体重新生成", "可以"),
            ("相同输入得到相同结果", "取决于工程设置", "无法保证", "种子相同，结果就相同"),
            ("用 git 管理修改历史", "工程文件是二进制", "只留下提示词", "通过乐谱的 diff 查看"),
            ("音源来源署名", "需要自己追踪", "遵循服务条款", "每次渲染时自动判断"),
            ("运行环境", "桌面应用", "云端", "本地、离线"),
        ),
        "pip": (
            '也可以从 PyPI 安装。这种方式只安装不到 1 MB 的引擎，合成音色可以立即使用。第二条命令会下载约 1.5 GB 的乐器录音。如果想少下载一些，可以省略这条命令，并在渲染命令后加上 `--fetch`，它只下载这次渲染需要的录音。',
            '指南和示例不包含在 PyPI 的包里，请在 GitHub 仓库中阅读。',
        ),
        "start": (
            "快速开始",
            "最快的方法是让智能体来安装。把下面这一行粘贴到 Codex 或 Claude Code 这类能执行 shell 的智能体中。",
            "智能体会按照 [INSTALL.md](INSTALL.md) 的步骤克隆仓库，把它安装到虚拟环境中，渲染一个音效来确认安装"
            "成功，然后告诉你安装位置和使用方法。",
            "如果想自己安装，请按照下面的步骤操作。SynthDive 在 Python 3.10 及以上版本运行，只需要 NumPy 这一个"
            "依赖包。仓库里带有乐器录音，所以下载量约为 1.5 GB，安装后占用约 3 GB 磁盘空间。先克隆仓库并安装。",
            "安装完成后，试着做一个音效和一段 8 小节的背景音乐。",
            "渲染结束后，结果信息会以一行 JSON 的形式输出。智能体根据这段输出来确认时长和音量是否合适、循环衔接"
            "是否平滑、是否需要署名。下面是渲染 `trail` 时的输出，这里只摘出了主要字段。",
            "加上 `--score-out` 选项，渲染所用的乐谱会保存为 JSON 文件。在这个文件里只改想改的音，再重新渲染，"
            "就能得到只有那一部分发生变化的音频。",
        ),
        "sounds": ("内置音源",
                   "SynthDive 自带乐器录音和合成音色，安装后不需要另外准备音源，就可以直接开始写曲子。下面的数量以 "
                   "`synthdive list` 的结果为准。",
                   "全部乐器和演奏法整理在 [README](README.zh-CN.md#内置音源) 中。"),
        "counts": ("音色", "BGM 预设", "音效预设", "生活录音", "内置声部"),
        "license": (
            "许可与署名",
            "SynthDive 的代码和文档以 [MIT 许可](LICENSE)发布。成果和内置音源适用以下条件。",
            "**成果**：用 SynthDive 渲染的 WAV 和自己写的乐谱，归制作者所有。可以放进商业游戏中发行。",
            "**内置音源**：内置录音不适用 MIT 许可，而是遵循原作者指定的 CC0 或 CC BY 许可。没有任何录音带有"
            "非商业性使用、相同方式共享或禁止演绎的条件。",
            "发行使用了 CC BY 录音的音频时，必须标明来源。SynthDive 每次渲染时都会检查是否用到了需要署名的录音，"
            "并通过 `attribution_required` 的值告知。需要署名时，它会在 WAV 旁边生成一个写有署名文字的 "
            "`.credits.txt` 文件。如果有多个音频，可以用 `synthdive credits` 命令把署名文字合并成一份。内置音源的"
            "全部来源整理在 [CREDITS.txt](synthdive/banks/CREDITS.txt) 中。",
        ),
        "docs": (
            "文档", "更详细的内容可以在下面的文档中查看。",
            ("[README](README.zh-CN.md)", "更详细地说明乐谱的处理、内置音源和 OpenAI Sound 的配合使用"),
            ("[INSTALL.md](INSTALL.md)", "列出智能体安装时遵循的步骤"),
            ("[参考手册](docs/reference.md)", "说明全部音色与演奏法、预设、采样器和乐谱规则"),
            ("[作曲指南](docs/composition/README.md)", "说明智能体接到作曲请求时遵循的工作顺序"),
            ("[AGENTS.md](AGENTS.md)", "列出智能体在仓库中需要遵守的规则"),
        ),
        "korean": "指南和参考手册目前以韩语撰写。",
        "footer": "代码和文档采用 MIT 许可，内置录音采用 CC0 或 CC BY 许可。",
        "releases": "发布版本",
    },
)


def repo_url(target):
    """Turn a path in the repository into its address on GitHub."""
    path, _, anchor = target.partition("#")
    if not (ROOT / path).exists():
        raise FileNotFoundError(path)
    kind = "tree" if (ROOT / path).is_dir() else "blob"
    return f"{REPO}/{kind}/main/{path}" + (f"#{anchor}" if anchor else "")


def edition(target, lang):
    """Give the English edition of a Korean document on the English page, if there is one."""
    english = target.removesuffix(".md") + ".en.md"
    return english if lang == "en" and (ROOT / english).exists() else target


def md(text):
    """Convert the inline Markdown that the README sentences use: code, bold and links."""
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda match: f'<a href="{repo_url(match.group(2))}">{match.group(1)}</a>', text)


def code(page, name, text, copy=True):
    button = (f'<button type="button" data-copy="{name}" data-done="{page["copy"][1]}">{page["copy"][0]}</button>'
              if copy else "")
    return f'<div class="code"><pre id="{name}">{html.escape(text, quote=False)}</pre>{button}</div>'


def waveform(label):
    width, height, count = 1080, 150, 150
    step = width / count
    bars = []
    for index, level in enumerate(LEVELS):
        half = max(2.0, level * (height / 2 - 4))
        bars.append(f'<rect x="{index * step:.1f}" y="{height / 2 - half:.1f}" width="{step * 0.56:.1f}" '
                    f'height="{half * 2:.1f}" rx="{step * 0.28:.1f}"/>')
    return (f'<svg class="wave" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
            f'<defs><linearGradient id="wave" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{width}" y2="0">'
            '<stop offset="0" stop-color="#22d3ee"/><stop offset="0.55" stop-color="#a78bfa"/>'
            '<stop offset="1" stop-color="#f472b6"/></linearGradient></defs>'
            f'<g fill="url(#wave)">{"".join(bars)}</g></svg>')


def head(page, up):
    url = BASE + page["path"]
    alternates = "".join(f'<link rel="alternate" hreflang="{other["lang"]}" href="{BASE}{other["path"]}">\n'
                         for other in PAGES)
    data = {"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": "SynthDive",
            "description": page["description"], "url": url, "codeRepository": REPO,
            "programmingLanguage": "Python", "license": "https://spdx.org/licenses/MIT.html",
            "inLanguage": page["lang"]}
    title, description = html.escape(page["title"]), html.escape(page["description"])
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SynthDive">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{page["locale"]}">
<meta property="og:image" content="{BASE}assets/social.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1020">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}site.css">
<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>"""


def clip_cards(page, up):
    cards = []
    for (name, target), (title, text, label) in zip(CLIPS, page["clips"]):
        cards.append(f"""<article class="clip">
<video controls preload="none" playsinline width="1280" height="720" poster="{up}assets/posters/{name}.jpg">
<source src="{up}assets/demos/{name}.mp4" type="video/mp4">
</video>
<h3>{title}</h3>
<p>{text} <a href="{repo_url(edition(target, page["lang"]))}">{label}</a></p>
</article>""")
    return "\n".join(cards)


def table(rows):
    header = "".join(f'<th scope="col">{cell}</th>' if cell else "<td></td>" for cell in rows[0])
    body = "".join("<tr>" + f'<th scope="row">{row[0]}</th>' + "".join(f"<td>{cell}</td>" for cell in row[1:])
                   + "</tr>\n" for row in rows[1:])
    return f'<div class="scroll"><table>\n<thead><tr>{header}</tr></thead>\n<tbody>\n{body}</tbody>\n</table></div>'


def render(page):
    up = "../" if page["path"] else ""
    nav = "".join(f'<a href="#{anchor}">{label}</a>'
                  for anchor, label in zip(("listen", "compare", "quick-start", "sounds", "docs"), page["nav"]))
    languages = "".join(f'<b aria-current="page">{other["name"]}</b>' if other is page else
                        f'<a href="{up}{other["path"]}" lang="{other["lang"]}" hreflang="{other["lang"]}">'
                        f'{other["name"]}</a>' for other in PAGES)
    chips = "".join(f"<li>{chip}</li>" for chip in page["chips"])
    start, sounds, terms, docs = page["start"], page["sounds"], page["license"], page["docs"]
    stats = "".join(f"<div><dd>{COUNTS[key]}</dd><dt>{label}</dt></div>"
                    for key, label in zip(COUNT_KEYS, page["counts"]))
    doc_rows = "".join(f"<li>{md(link)}<span>{text}</span></li>" for link, text in docs[2:])
    note = f'<p class="note">{page["korean"]}</p>' if page["korean"] else ""
    return f"""<!doctype html>
<html lang="{page["lang"]}">
<head>
{head(page, up)}
</head>
<body>
<header class="top">
<a class="mark" href="#top"><img src="{up}assets/favicon.svg" alt="" width="24" height="24">SynthDive</a>
<nav class="sections">{nav}</nav>
<nav class="languages">{languages}</nav>
<a class="repo" href="{REPO}">GitHub</a>
</header>
<main id="top">
<section class="hero">
<h1><span class="brand">SynthDive</span> <span class="tagline">{page["tagline"]}</span></h1>
<p class="lede">{page["lede"][0]}<br>{page["lede"][1]}</p>
<div class="prompt">
<p>{page["prompt_label"]}</p>
{code(page, "prompt", page["prompt"])}
</div>
<p class="cta"><a class="primary" href="{REPO}">{page["cta"][0]}</a><a href="#listen">{page["cta"][1]}</a></p>
<ul class="chips">{chips}</ul>
{waveform(page["wave"])}
</section>
<section class="intro">
<p>{page["intro"]}</p>
</section>
<section id="listen">
<h2>{page["listen"][0]}</h2>
<p>{page["listen"][1]}</p>
<div class="clips">
{clip_cards(page, up)}
</div>
<p class="note">{md(page["credits"])}</p>
</section>
<section id="compare">
<h2>{page["compare"][0]}</h2>
<p>{page["compare"][1]}</p>
{table(page["table"])}
</section>
<section id="quick-start">
<h2>{start[0]}</h2>
<p>{md(start[1])}</p>
{code(page, "install", page["prompt"])}
<p>{md(start[2])}</p>
<p>{md(start[3])}</p>
{code(page, "manual", MANUAL)}
<p>{md(page["pip"][0])}</p>
{code(page, "pip", PIP)}
<p>{md(page["pip"][1])}</p>
<p>{md(start[4])}</p>
{code(page, "try", TRY)}
<p>{md(start[5])}</p>
{code(page, "result", RESULT, copy=False)}
<p>{md(start[6])}</p>
{code(page, "rerender", RERENDER)}
</section>
<section id="sounds">
<h2>{sounds[0]}</h2>
<p>{md(sounds[1])}</p>
<dl class="stats">{stats}</dl>
<p class="note">{md(sounds[2])}</p>
</section>
<section id="license">
<h2>{terms[0]}</h2>
<p>{md(terms[1])}</p>
<ul>
<li>{md(terms[2])}</li>
<li>{md(terms[3])}</li>
</ul>
<p>{md(terms[4])}</p>
</section>
<section id="docs">
<h2>{docs[0]}</h2>
<p>{docs[1]}</p>
<ul class="doclist">{doc_rows}</ul>
{note}
</section>
</main>
<footer>
<p>{page["footer"]}</p>
<p><a href="{REPO}">GitHub</a><a href="{REPO}/releases">{page["releases"]}</a><a href="{up}llms.txt">llms.txt</a></p>
</footer>
<script src="{up}site.js"></script>
</body>
</html>
"""


def sitemap():
    links = "".join(f'    <xhtml:link rel="alternate" hreflang="{page["lang"]}" href="{BASE}{page["path"]}"/>\n'
                    for page in PAGES)
    urls = "".join(f"  <url>\n    <loc>{BASE}{page['path']}</loc>\n{links}  </url>\n" for page in PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n')


def llms():
    return f"""# SynthDive

> SynthDive is a game audio engine that AI coding agents can operate directly, and a programmable DAW. The agent writes a score as JSON and SynthDive renders it to WAV. It runs locally and offline, with no API key. It needs Python 3.10 or later and NumPy, and its code is under the MIT license.

Use SynthDive when a task needs game music or sound effects as audio files, and the result must be editable note by note, identical for the same seed and trackable in git as a score diff. It is driven from a shell. A command that succeeds prints its result as one line of JSON on standard output. A command that fails exits with code 1 and prints a JSON error on standard error.

SynthDive comes with {COUNTS["voices"]} voices, {COUNTS["bgm"]} BGM presets, {COUNTS["sfx"]} SFX presets, {COUNTS["foley"]} foley recordings and {COUNTS["parts"]} built-in parts. A clone of the repository includes the instrument recordings, so the download is about 1.5 GB and the install uses about 3 GB of disk. The package on PyPI is the engine alone, under 1 MB, and downloads recordings on request. The built-in recordings are CC0 or CC BY, and every render reports whether attribution is required.

To install SynthDive, read INSTALL.md and follow it. It covers the clone and the smaller install from PyPI. With the PyPI package, `synthdive banks install --all` downloads every recording, and `--fetch` on a render downloads only what that render needs.

## Install

- [INSTALL.md]({RAW}INSTALL.md): Install, update and removal steps written for an agent to follow
- [PyPI package](https://pypi.org/project/synthdive/): The engine without the recordings, installed with `pip install synthdive`
- [SynthDive skill]({RAW}skills/synthdive/SKILL.md): An agent skill that says when to use SynthDive, how to find it and how to check a render

## Docs

- [README]({RAW}README.md): What SynthDive is, quick start, working with scores, built-in sounds, the OpenAI Sound workflow and the license
- [AGENTS.md]({RAW}AGENTS.en.md): Rules an agent follows when it composes in the repository
- [Reference]({RAW}docs/reference.en.md): Every voice and articulation, the presets, the sampler and the score rules
- [Composition guide]({RAW}docs/composition/README.en.md): The order of work an agent follows when asked for a piece
- [Writing melodies and chord progressions]({RAW}docs/composition/melody.en.md): How to write the notes of a melody, bass and harmony directly
- [Scene conventions]({RAW}docs/composition/scenes.en.md): Musical conventions of each kind of game scene
- [Project audio guide]({RAW}docs/composition/project-audio.en.md): How to keep the music and sound effects of one game consistent
- [OpenAI Sound guide]({RAW}docs/composition/openai-sound.en.md): How to turn recordings generated with OpenAI Sound into playable instruments

## Examples

- [Tidebell]({RAW}tidebell/README.en.md): Village, field, dungeon and battle themes and sound effects of one game
- [The Black Gate]({RAW}examples/choir/BATTLE.en.md): Boss battle music for SATB choir and orchestra
- [SFX styles]({RAW}examples/sfx_styles/README.en.md): The same six actions in cartoon, realistic and sci-fi textures
- [Orbit 7]({RAW}examples/orbit7/README.en.md): Sounds of the same sci-fi equipment in two treatments
- [Sound layers]({RAW}examples/sound_layers/README.en.md): Multisampled instruments built from OpenAI Sound recordings

## Optional

- [README in Korean]({RAW}README.ko.md)
- [README in Japanese]({RAW}README.ja.md)
- [README in Simplified Chinese]({RAW}README.zh-CN.md)
- [Credits for the built-in sounds]({RAW}synthdive/banks/CREDITS.txt)
- [Releases]({REPO}/releases)
- [Website]({BASE})
"""


def posters():
    folder = DOCS / "assets" / "posters"
    folder.mkdir(parents=True, exist_ok=True)
    for name, _ in CLIPS:
        target = folder / f"{name}.jpg"
        if not target.exists():
            source = DOCS / "assets" / "demos" / f"{name}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(source), "-frames:v", "1",
                            "-vf", "scale=960:-2", "-q:v", "4", str(target)], check=True)


def main():
    global COUNTS, LEVELS
    catalog = json.loads(subprocess.run([sys.executable, "-m", "synthdive", "list"], cwd=ROOT, check=True,
                                        capture_output=True, text=True).stdout)
    COUNTS = {key: len(catalog[key]) for key in COUNT_KEYS}
    LEVELS = levels()
    posters()
    for page in PAGES:
        target = DOCS / page["path"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page), encoding="utf8")
        print(target)
    for name, text in (("sitemap.xml", sitemap()), ("llms.txt", llms()), (".nojekyll", "")):
        (DOCS / name).write_text(text, encoding="utf8")
        print(DOCS / name)


if __name__ == "__main__":
    main()
