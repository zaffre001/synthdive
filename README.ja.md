<p align="center">
  <img src="docs/assets/hero.svg" alt="SynthDive — trail プリセットをレンダリングした波形" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.ko.md">한국어</a> ·
  <b>日本語</b> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

<h3 align="center">AI が直接扱えるゲームオーディオ制作エンジン、そしてプログラム可能な DAW</h3>

<p align="center">
  音符と音色を JSON で書くと WAV が出力されます。<br>
  GUI も API キーもネットワークも要りません。
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-22d3ee"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-a78bfa">
  <img alt="依存関係: NumPy のみ" src="https://img.shields.io/badge/deps-NumPy%20only-f472b6">
  <img alt="オフラインレンダリング" src="https://img.shields.io/badge/render-offline-94a3b8">
</p>

<p align="center">
  <a href="#聴いてみる">聴いてみる</a> ·
  <a href="#30秒で音を出す">クイックスタート</a> ·
  <a href="#エージェントに任せる">エージェントに任せる</a> ·
  <a href="#収録内容">内蔵音源</a> ·
  <a href="#codex-と-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">リファレンス</a>
</p>

---

## 聴いてみる

すべての音源は、このリポジトリの楽譜を SynthDive でレンダリングしたものです。再生ボタンを押して、音声をオンにしてください。GitHub のプレーヤーはミュートの状態で始まります。

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/dbcc6af8-6b76-4987-b38d-7ba6c69525d2

<b>引き潮の鐘</b><br>
1 つのゲームの村・フィールド・ダンジョン・戦闘の音楽。 <a href="tidebell/README.md">ドキュメント</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/ff115a86-e23c-422a-8149-2e6c74b88cfa

<b>黒い城門</b><br>
混声合唱と管弦楽で書いたボス戦。 <a href="examples/choir/BATTLE.md">ドキュメント</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/d128a350-c518-4749-9be4-49815250de5d

<b>窓際の席</b><br>
ピアノの 1 フレーズを、旋律と和声で別々に推敲。 <a href="examples/window_seat/score.py">楽譜</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/5d4260a3-c514-4f0b-82af-009148db021e

<b>効果音スタイル</b><br>
6 つの動作をカートゥーン、リアル、SF で。 <a href="examples/sfx_styles/README.md">ドキュメント</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/cc0feec2-24bc-4b70-8af9-f2998d037e7d

<b>軌道 7 号</b><br>
同じ SF 機器の音を 2 通りの演出で。 <a href="examples/orbit7/README.md">ドキュメント</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/74d61704-48e5-4d98-9623-4d8387f38e34

<b>エレキギターのセッション</b><br>
タッピング、ダイブボム、フルバンド。 <a href="examples/guitar">楽譜と TAB</a>
    </td>
  </tr>
</table>

音源に使われた録音の出典は [CREDITS.md](docs/assets/demos/CREDITS.md) にあります。

## なぜ SynthDive か

コーディングエージェントはテキストを読み書きします。DAW はマウスで操作するもので、生成系オーディオモデルの結果は音符単位で直せません。SynthDive は曲全体を 1 つのテキスト楽譜として扱うので、エージェントが自分で書き、耳の代わりに数値で確認し、3 小節目の 1 音だけを直して再レンダリングできます。

| | GUI DAW | 生成系オーディオモデル | SynthDive |
| --- | :---: | :---: | :---: |
| エージェントが直接操作 | 難しい | プロンプトのみ | 楽譜 JSON と CLI |
| 1 音だけ直す | 可能 | 再生成 | 可能 |
| 同じ入力から同じ結果 | プロジェクト次第 | 保証されない | シードまで固定 |
| 変更履歴を git で管理 | バイナリのプロジェクトファイル | プロンプトのみ | 楽譜の diff |
| 音源のクレジット表記 | 自分で追跡 | サービスの規約による | レンダリングごとに自動判定 |
| 実行環境 | デスクトップアプリ | クラウド | ローカル、オフライン |

## 30秒で音を出す

Python 3.10 以上が必要です。内蔵音源を含むため、リポジトリの容量は約 1.4 GB です。

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

効果音を 1 つと、8 小節の BGM をレンダリングします。

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

コマンドは結果を 1 行の JSON で返します。エージェントはこの値で長さ、音量、ループの境界、クレジット表記の要否を確認します。以下は一部のフィールドだけを抜粋したものです。

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

`--score-out` で保存した楽譜を直して再レンダリングすると、直した部分だけが変わります。

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

## エージェントに任せる

Codex や Claude Code のようにシェルを使えるエージェントでリポジトリを開き、次のように依頼します。エージェントは [AGENTS.md](AGENTS.md) と[作曲ガイド](docs/composition/README.md)を読み、楽譜を自分で書きます。

```text
このリポジトリの AGENTS.md を読んで、SynthDive で作業してください。
雨の降る港町のフィールド BGM を 16 小節のループで作り、
アイテム取得・メニュー決定・キャンセルの効果音 3 つを同じ素材で揃えてください。
楽譜と判断の記録は audio/ 以下に残してください。
```

エージェント向けに用意されているもの:

- **作曲ガイド**: [旋律とコード進行を直接書く](docs/composition/melody.md)、[場面ごとの音楽の慣習](docs/composition/scenes.md)、[プロジェクト別オーディオガイド](docs/composition/project-audio.md)
- **フィードバックの記録**: 聴いて直した内容を楽譜の隣に残し、次の作業に引き継ぐための[手順](docs/composition/feedback.md)
- **機械が読める出力**: 成功時は stdout に 1 行の JSON、失敗時は終了コード 1 と stderr の JSON エラー
- **一覧の取得**: `synthdive list` が音色、プリセット、奏法、音域、出典を JSON で返します

ガイドとリファレンスは現在、韓国語で書かれています。

## 楽譜がそのままプロジェクトファイル

楽譜はイベントの配列です。標準入力からそのままレンダリングできます。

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

Python ではプリセットを読み込み、必要なイベントだけを書き換えます。

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

DAW でしていた作業を、同じ楽譜の中で行います。

| DAW でしていたこと | SynthDive では |
| --- | --- |
| トラックに楽器を重ねる、キーボードスプリット | [パートプリセット](docs/reference.md#파트-프리셋)のレイヤー、音域、ベロシティ範囲 |
| インサートエフェクト | [パートエフェクト](docs/reference.md#파트-이펙트)とギターペダル 14 種 |
| サンプルの切り出し、チューニング、タイムストレッチ | [WAV サンプラー](docs/reference.md#wav-샘플러)の `classic`・`loop`・`stretch` モード |
| ループを曲のキーと BPM に合わせる | `synthdive sample loop.wav --key Am --bpm 100` |
| マイク録音 | `synthdive record --seconds 3`(FFmpeg が必要) |
| マスターレベル | `peak_db`、`soft_clip`、`room` |

## 収録内容

数は `synthdive list` の結果です。インストールするだけですべて使えます。

| 音色 | BGM プリセット | 効果音プリセット | 生活音の録音 | 内蔵パート |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **30** | **122** | **46** | **18** |

<details>
<summary><b>楽器と奏法を見る</b></summary>

| 分類 | 内容 |
| --- | --- |
| エレキギター | ピッキング、ゴーストノート、パワーコード、ベンド、パームミュート、トレモロピッキング、スライド、ピッキングハーモニクス、両手タッピング、トレモロアームとダイブボム、[フルバンドセッション](docs/reference.md#일렉기타-풀밴드-세션-재현) |
| ベース | 指弾き、ピック、スラップ、プル、ゴーストノート、ハンマリング、プリング |
| 弦楽器 | レガート、スタッカート、トレモロ、ビブラート、ピチカート、スピッカート、ソロとセクション |
| 管楽器 | 金管と木管、レガート、フラッタータンギング |
| 鍵盤とマレット | ピアノのペダル・リリース・グリッサンド、ハープのグリッサンド・アルペジオ・ハーモニクス、マリンバのロールとデッドストローク |
| 合唱とボーカル | 声部別の混声合唱(pp、メッサ・ディ・ヴォーチェ、forte)、母音別の発声、ボーカルチョップ |
| FM シンセ | Yamaha DX7 のベース・エレクトリックピアノ・ブラス、TX81Z のベースとドラム、Lately Bass の再現版 |
| 打楽器 | 19 ピースのドラムキット、ティンパニ、コンサートバスドラム、コンガ・ボンゴ・カホン、ティンバレス、タンバリン、シェイカー、ウィンドチャイム |
| 生活音 | ドア、スイッチ、鍵、引き出しなどの [foley](docs/reference.md#생활-녹음-foley) 46 種と、ノイズから作る風と波 |
| 効果音スタイル | 同じ動作をカートゥーン、リアル、SF の 3 つの質感で |

楽器ごとの使い方とデモ用コマンドは[リファレンス](docs/reference.md)にあります。

</details>

## Codex と OpenAI Sound

Codex で SynthDive を使うと、生成した音源と楽譜ベースの制作を 1 つの作業の中で組み合わせられます。Codex が OpenAI Sound で効果音やアンビエンスを生成し、SynthDive がその音を素材として受け取って曲に合わせます。

```sh
# Codex が OpenAI Sound で作った音源を samples/ に WAV で保存したあと
synthdive analyze samples/harbor-rain.wav
synthdive sample samples/harbor-rain.wav --mode loop --duration 6 -o output/rain-bed.wav
synthdive sample samples/gen-riff.wav --source-key 'F#min' --source-bpm 120 \
  --key Am --bpm 100 -o output/riff.wav --score-out output/riff.json
```

- **役割分担**: 内蔵音源では出しにくい質感は OpenAI Sound で作り、チューニング、切り出し、ループ、ミックスは SynthDive の楽譜で行います。
- **必要なもの**: OpenAI Sound は Codex の機能で、OpenAI のアカウントとプランが必要です。SynthDive は OpenAI API を呼び出さず、保存された WAV ファイルを読み込むだけです。
- **権利の確認**: 生成した音源の利用条件は OpenAI の規約に従います。[自分で読み込んだファイルのライセンス](docs/reference.md#음원-라이선스와-크레딧)は SynthDive では判定しません。

Splice Sounds のサンプルをプロジェクトごとに登録・検証する Codex スキルも、必要に応じてインストールできます。

```sh
synthdive skill install splice
```

## ライセンスとクレジット

- **コードとドキュメント**: [MIT](LICENSE)
- **成果物**: レンダリングした WAV と自分で書いた楽譜は作った人のものです。商用ゲームに入れて配布できます。
- **内蔵音源**: 原著作者の CC0 または CC BY ライセンスに従います。非営利、継承、改変禁止の条件が付いた音源はありません。

CC BY の録音を使ったレンダリングでは、レポートの `attribution_required` が `true` になり、WAV の隣に表記文を収めた `.credits.txt` が作られます。複数ファイルのクレジットは `synthdive credits` でまとめられます。すべての出典は [CREDITS.txt](synthdive/banks/CREDITS.txt) にあります。

## ドキュメント

| ドキュメント | 内容 |
| --- | --- |
| [リファレンス](docs/reference.md) | すべての音色、奏法、プリセット、サンプラー、楽譜のルール |
| [作曲ガイド](docs/composition/README.md) | エージェントが曲を依頼されたときの作業手順 |
| [AGENTS.md](AGENTS.md) | エージェントがこのリポジトリで守るルール |

```sh
python3 -m unittest discover -s tests
```
