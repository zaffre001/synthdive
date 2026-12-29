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
  エージェントが楽譜を JSON で書くと、SynthDive が WAV にレンダリングします。<br>
  ローカルでオフラインのまま動作し、API キーは不要です。
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="依存関係: NumPy のみ" src="docs/assets/badges/deps.svg">
  <img alt="オフラインレンダリング" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#聴いてみる">聴いてみる</a> ·
  <a href="#クイックスタート">クイックスタート</a> ·
  <a href="#エージェントに任せる">エージェントに任せる</a> ·
  <a href="#内蔵音源">内蔵音源</a> ·
  <a href="#codex-と-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">リファレンス</a>
</p>

---

SynthDive は AI が使う DAW です。コーディングエージェントにプロンプトだけで音楽を頼むと、品質の低い音源になります。生成系オーディオモデルを使うと、テンポがずれる箇所が出たり、結果を 1 音ずつ直すことが難しかったりします。SynthDive はこの問題を解決するために作られた、エージェント向けのゲームオーディオ制作エンジンであり、プログラム可能な DAW です。エージェントが自分で楽譜を書き、結果を数値で分析し、直したい部分だけを修正できます。

## 聴いてみる

まず、SynthDive で作った音楽と効果音を聴いてみてください。以下の音源はすべて、このリポジトリにある楽譜をそのままレンダリングしたものです。GitHub のプレーヤーはミュートの状態で始まるので、再生したあと音声をオンにしてください。

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>引き潮の鐘</b><br>
1 本のゲームに入る村、フィールド、ダンジョン、戦闘の音楽を続けて再生します。<a href="tidebell/README.md">制作ドキュメントを見る</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>黒い城門</b><br>
混声合唱と管弦楽で書いたボス戦の音楽です。<a href="examples/choir/BATTLE.md">制作ドキュメントを見る</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>窓際の席</b><br>
ピアノの 1 フレーズの旋律と和声を別々に推敲して仕上げた曲です。<a href="examples/window_seat/score.py">楽譜を見る</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>効果音スタイル</b><br>
同じ 6 つの動作を、カートゥーン、リアル、SF の質感でそれぞれ作りました。<a href="examples/sfx_styles/README.md">制作ドキュメントを見る</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>軌道 7 号</b><br>
同じ SF 機器の音を 2 通りの演出で作り、比較します。<a href="examples/orbit7/README.md">制作ドキュメントを見る</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>エレキギターのセッション</b><br>
タッピングとトレモロアームの奏法を使ったギターソロを、フルバンドの伴奏とともに演奏します。<a href="examples/guitar">楽譜と TAB を見る</a>
    </td>
  </tr>
</table>

これらの音源に使われている録音の出典は、[CREDITS.md](docs/assets/demos/CREDITS.md) で確認できます。

## 既存の方法との違い

エージェントでゲームオーディオを作る方法は、大きく分けて 3 つあります。GUI の DAW を操作させる方法、生成系オーディオモデルに任せる方法、SynthDive で楽譜を書かせる方法です。この 3 つには次のような違いがあります。

| | GUI DAW | 生成系オーディオモデル | SynthDive |
| --- | :---: | :---: | :---: |
| エージェントの扱い方 | 画面操作が必要 | プロンプトのみ | 楽譜 JSON と CLI |
| 1 音だけ修正する | 可能 | 全体を再生成 | 可能 |
| 同じ入力で同じ結果 | プロジェクト設定による | 保証されない | シードが同じなら常に同じ |
| git で変更履歴を管理 | プロジェクトファイルがバイナリ | プロンプトしか残らない | 楽譜の diff で確認 |
| 音源の出典表記 | 自分で追跡する | サービスの規約に従う | レンダリングのたびに自動判定 |
| 実行環境 | デスクトップアプリ | クラウド | ローカル、オフライン |

## クイックスタート

いちばん早い方法は、エージェントにインストールを任せることです。Codex や Claude Code のようにシェルを実行できるエージェントに、次の 1 行を貼り付けてください。

```text
https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md を読んで、その手順どおりに SynthDive をインストールしてください。
```

エージェントは [INSTALL.md](INSTALL.md) の手順に沿ってリポジトリを取得し、仮想環境にインストールし、効果音を 1 つレンダリングしてインストールを確認したあと、インストール先と使い方を知らせます。

自分でインストールする場合は、以下の手順に従ってください。SynthDive は Python 3.10 以上で動作し、必要なパッケージは NumPy だけです。楽器の録音が同梱されているため、ダウンロードは約 1.5 GB で、インストール後は約 3 GB のディスクを使用します。まずリポジトリを取得してインストールします。

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

PyPI からインストールすることもできます。この方法では 1 MB 未満のエンジンだけをインストールし、合成音色はすぐに使えます。2 つ目のコマンドは、約 1.5 GB の楽器の録音をダウンロードします。ダウンロードを減らしたい場合は、このコマンドを省略して、レンダリングのコマンドに `--fetch` を付けてください。そのレンダリングに必要な録音だけをダウンロードします。

```sh
pip install synthdive
synthdive banks install --all
```

ガイドとサンプルは PyPI のパッケージに含まれていません。このリポジトリで読んでください。

インストールが終わったら、効果音を 1 つと 8 小節の BGM を作ってみます。

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

レンダリングが終わると、結果の情報が 1 行の JSON で出力されます。エージェントはこの出力を見て、長さと音量が合っているか、ループが滑らかにつながるか、出典表記が必要かを確認します。以下は `trail` をレンダリングしたときの出力から、主な項目だけを抜き出したものです。

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

`--score-out` オプションを付けると、レンダリングに使われた楽譜が JSON ファイルとして保存されます。このファイルで直したい音だけを書き換えてからもう一度レンダリングすると、その部分だけが変わった音源が得られます。

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

### アップデート

エージェントに任せる場合は、次の 1 行を貼り付けてください。

```text
https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md を読んで、SynthDive をアップデートしてください。
```

自分でアップデートする場合は、インストールした方法に合うコマンドを実行してください。リポジトリを取得してインストールした場合は、そのフォルダで実行します。

```sh
git pull --ff-only
```

PyPI からインストールした場合は、次のコマンドを実行します。2 つ目のコマンドは、足りない録音と変更された録音だけをダウンロードします。レンダリングで `--fetch` を使う場合は省略してください。

```sh
pip install --upgrade synthdive
synthdive banks install --all
```

特定のバージョンのタグを取得してインストールした場合は、[INSTALL.md のアップデート手順](INSTALL.md#updating-and-removing)に従ってください。

## エージェントに任せる

SynthDive は、人がコマンドを直接入力するよりも、エージェントに任せて使うように作られています。Codex や Claude Code のようにシェルを実行できるエージェントでこのリポジトリを開き、作りたい音を言葉で依頼してください。たとえば次のように依頼します。

```text
このリポジトリの AGENTS.md を読んで、SynthDive で作業してください。
雨の降る港町に合うフィールド BGM を、16 小節のループで作ってください。
アイテム取得、メニュー決定、キャンセルの効果音も、BGM に合う音色で 1 つずつ作ってください。
楽譜と作業記録は audio/ フォルダに残してください。
```

依頼を受けたエージェントは、[AGENTS.md](AGENTS.md) と[作曲ガイド](docs/composition/README.md)を読んで、自分で楽譜を書きます。エージェントの作業に必要な資料は、リポジトリに含まれています。

- **作曲ガイド**: [旋律とコード進行を直接書く方法](docs/composition/melody.md)、[シーン別の音楽の慣習](docs/composition/scenes.md)、[1 本のゲームの音に一貫性を持たせる方法](docs/composition/project-audio.md)を説明しています。
- **フィードバックの記録**: 聴いて直した内容を楽譜のそばに残しておくと、次の作業に引き継げます。記録の方法は[フィードバックの手順](docs/composition/feedback.md)にあります。
- **JSON 出力**: コマンドは成功すると結果を 1 行の JSON で標準出力に書き出し、失敗すると終了コード 1 とともに JSON のエラーを標準エラーに書き出します。そのため、エージェントは結果をすぐに読んで次の作業を決められます。
- **音色の一覧**: `synthdive list` を実行すると、使える音色、プリセット、奏法、音域、出典を JSON で確認できます。

ガイドとリファレンスは現在、韓国語で書かれています。

どのプロジェクトからでもエージェントが自分で SynthDive を見つけて使えるようにするには、SynthDive スキルをインストールしてください。スキルは、SynthDive をいつ使うか、どこで見つけるか、レンダリング結果をどう確認するかをエージェントに伝えます。SynthDive がまだインストールされていない場合、エージェントはインストールする前に確認を求めます。次のコマンドは、Claude Code、Codex、Cursor など、選んだエージェントにスキルをインストールします。

```sh
npx skills add https://github.com/zaffre001/synthdive/tree/main/skills/synthdive
```

Claude Code では、プラグインとしてもインストールできます。

```text
/plugin marketplace add https://raw.githubusercontent.com/zaffre001/synthdive/main/.claude-plugin/marketplace.json
/plugin install synthdive@synthdive
```

どちらの方法も、スキルのフォルダだけをダウンロードします。どちらのコマンドでも短い形式の `zaffre001/synthdive` を使えますが、その場合は約 1.5 GB のリポジトリ全体をダウンロードします。

## 楽譜を直接扱う

SynthDive では、楽譜がそのままプロジェクトファイルです。楽譜は、いつどの音色でどの音を鳴らすかをイベントとして並べた JSON です。次のように、ファイルを作らずに標準入力から渡して、そのままレンダリングすることもできます。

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

Python でも同じ作業ができます。次の例では、`pursuit` プリセットを読み込み、ハイハットの音量だけを半分にしてレンダリングします。

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

DAW でマウスを使って行っていた作業は、SynthDive では楽譜のフィールドやコマンドで行います。よく使う作業は次のように対応します。

| DAW で行う作業 | SynthDive での方法 |
| --- | --- |
| 1 つのトラックに複数の楽器を重ねる、鍵盤を分割する | [パートプリセット](docs/reference.md#파트-프리셋)で、レイヤーごとに音域とベロシティ範囲を指定します |
| エフェクトをかける | [パートエフェクト](docs/reference.md#파트-이펙트)と 14 種のギターペダルを使います |
| サンプルを切り出し、調律し、長さを伸ばす | [WAV サンプラー](docs/reference.md#wav-샘플러)の `classic`、`loop`、`stretch` モードを使います |
| ループを曲のキーと BPM に合わせる | `synthdive sample loop.wav --key Am --bpm 100` を実行します |
| マイクで録音する | `synthdive record --seconds 3` を実行します。FFmpeg が必要です |
| 全体の音量と残響を調整する | 楽譜の `peak_db`、`soft_clip`、`room` の値を変更します |

楽譜は、人が読む五線譜として書き出すこともできます。`engrave` コマンドは楽譜の JSON を [GNU LilyPond](https://lilypond.org) のソースに変換し、LilyPond がインストールされていれば PDF も作ります。演奏者に楽譜を渡すときや、編曲を目で確認するときに使います。拍子記号、調、セクション名の指定方法は[リファレンス](docs/reference.md#사람이-읽는-악보로-내보내기)にあります。

```sh
synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.pdf
```

DAW で作業を続けることもできます。`daw` コマンドは楽譜を MIDI ファイル、トラックごとのステム WAV、基準ミックスとして書き出します。このフォルダはどの DAW でも開けます。`--daw` で Ableton Live, Logic Pro, GarageBand, FL Studio, REAPER, Cubase, Studio One, Bitwig Studio、Pro Tools のいずれかを指定すると、その DAW で読み込む手順も結果に含まれます。エージェントにこの作業をコマンド 1 回で任せるには、`synthdive skill install daw` で Codex スキルをインストールします。詳しくは [DAW への書き出し](docs/reference.md#daw로-내보내기) をご覧ください。

```sh
synthdive daw output/trail.json -o output/trail-daw --daw ableton
```

## 内蔵音源

SynthDive には楽器の録音と合成音色が同梱されているので、インストールするだけで、ほかの音源を用意しなくてもすぐに曲を作れます。以下の数は `synthdive list` で確認したものです。

| 音色 | BGM プリセット | 効果音プリセット | 生活音の録音 | 内蔵パート |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **36** | **122** | **46** | **18** |

<details>
<summary><b>内蔵の楽器と奏法をすべて見る</b></summary>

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
| 効果音スタイル | 同じ動作をカートゥーン、リアル、SF の 3 つの質感で作るプリセット |

楽器ごとの使い方とデモ用コマンドは、[リファレンス](docs/reference.md)で確認できます。

</details>

## Codex と OpenAI Sound

Codex に OpenAI Sound が接続されていれば、Sound で生成した録音を、SynthDive で演奏できる楽器にできます。内蔵音源にない楽器が必要なときに役立ちます。Codex に次のように依頼してください。

```text
OpenAI Sound でカリンバの E4 を弱・中・強それぞれ 2 回ずつ別々に生成して、SynthDive で演奏してください。
```

依頼を受けたエージェントは、3 つの段階で作業します。まず、どの音を何回生成するかの計画を立てます。次に、計画に沿って Sound で録音を 1 つずつ生成します。最後に、保存した WAV を分析して、演奏できる楽譜にします。

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# この段階で、Codex が計画にある録音を Sound で 1 つずつ生成し、WAV として保存します
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

この方法でできることと、知っておくべき点は次のとおりです。

- **マルチサンプル楽器を作る**: 同じ音を、強さや奏法を変えて何度か生成しておくと、演奏時にベロシティに合った録音が選ばれ、同じ音を繰り返しても録音が交互に再生されます。SynthDive は録音ごとに音程を測定して調律と音量をそろえ、無音の録音、音程が不安定な録音、重複した録音を除外します。
- **生成した旋律を編曲する**: Sound が作った短い独奏から音とリズムを抽出すると、その旋律をほかの楽器に編曲できます。手順は[丘の上の小さな駅の例](examples/sound_seed/README.md)で確認できます。
- **必要なアカウント**: Sound は Codex の機能なので、OpenAI のアカウントとプランが必要です。`synthdive sound` コマンド自体はオフラインで動作します。リクエストの一覧を作り、保存された WAV を読み込むだけで、Sound には直接接続しません。
- **利用条件**: Sound で生成した音源は、OpenAI の規約に従って使う必要があります。SynthDive が出典を判定するのは内蔵音源だけなので、[自分で読み込んだファイルのライセンス](docs/reference.md#음원-라이선스와-크레딧)は利用者が確認してください。

詳しい手順は、ガイド「[OpenAI Sound と SynthDive でゲーム音楽を作る](docs/composition/openai-sound.md)」にあります。[カリンバ、パームミュートギター、ピチカートチェロの例](examples/sound_layers/README.md)で実際に試すこともできます。

Splice Sounds から入手したサンプルを使う場合は、サンプルとライセンス証明書をプロジェクトごとに登録して検証する Codex スキルを追加でインストールできます。

```sh
synthdive skill install splice
```

## ライセンスとクレジット

SynthDive のコードとドキュメントは、[MIT ライセンス](LICENSE)で公開されています。成果物と内蔵音源には、次の条件が適用されます。

- **成果物**: SynthDive でレンダリングした WAV と自分で書いた楽譜は、作った人のものです。商用ゲームに入れて配布してもかまいません。
- **内蔵音源**: 内蔵の録音は MIT ライセンスではなく、原作者が定めた CC0 または CC BY ライセンスに従います。非営利、継承、改変禁止の条件が付いた録音はありません。

CC BY の録音を使った音源を配布するときは、出典を表記する必要があります。SynthDive はレンダリングのたびに、表記が必要な録音が使われたかどうかを確認して `attribution_required` の値で知らせ、必要な場合は表記文を収めた `.credits.txt` ファイルを WAV の隣に作ります。音源が複数ある場合は、`synthdive credits` コマンドで表記文を 1 つにまとめられます。内蔵音源のすべての出典は、[CREDITS.txt](synthdive/banks/CREDITS.txt) にまとめてあります。

## ドキュメント

さらに詳しい内容は、以下のドキュメントで確認できます。

| ドキュメント | 内容 |
| --- | --- |
| [リファレンス](docs/reference.md) | すべての音色と奏法、プリセット、サンプラー、楽譜のルールを説明しています |
| [作曲ガイド](docs/composition/README.md) | エージェントが曲を依頼されたときに従う作業の順序を説明しています |
| [AGENTS.md](AGENTS.md) | エージェントがこのリポジトリで守るべきルールを収めています |

テストは次のコマンドで実行します。

```sh
python3 -m unittest discover -s tests
```
