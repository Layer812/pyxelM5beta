# DENKO SPIN! / 工場に迷いこんだ猫をさがせ！

Saturday's adventure, following [DENKO DASH!](../DENKO_DASH/). Swing through an abandoned factory using an electromagnetic wire to find a missing cat. Five stages of retro scrolling action!

土曜日、工場に迷いこんだ猫を探しに出かけるデンコ。[DENKO DASH!](../DENKO_DASH/) に続く、電磁ワイヤーの反動と慣性を利用した全5面のレトロアクションゲームです。

<p align="center"><img src="assets/title.png" width="65%" alt="DENKO SPIN title artwork"></p>

## Download / ダウンロード

- [Standalone Web edition / WEB版](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_SPIN/R38/DENKO_SPIN_R38_WEB.html) — download and open locally with an internet connection / ダウンロードしてブラウザで開いてください（インターネット接続が必要です）。
- [DENKO SPIN! ZIP / Tab5・PC用ZIP](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_SPIN/R38/DENKO_SPIN_R38.zip)

## How to play / 起動方法

Desktop Pyxel: run from the repository root with all source files and assets present.

PC版：ソースとassetsフォルダを揃え、リポジトリのルートから実行します。

```sh
python -m pip install pyxel
python games/DENKO_SPIN/main.py
```

Alternatively, extract the ZIP and run `python main.py` from the extracted directory.

ZIPを展開したフォルダで `python main.py` を実行することもできます。

Tab5: copy the ZIP to microSD and select it in a compatible PyxelTab5OS launcher. No extraction required.

Tab5版：ZIPを展開せずmicroSDにコピーし、対応するPyxelTab5OSランチャーから選択してください。

## Controls / 操作方法

| Key / キー | Areas 1–4 / 1〜4面 | Area 5 / 5面 |
|---|---|---|
| ↑ | Jump / ジャンプ・解除 | Wire / ワイヤー |
| ← | Wire / ワイヤー | Left / 左移動・左キック |
| → | Kick / キック | Right / 右移動・右キック |
| ↓ | Reel / 巻き取り | Reel / 巻き取り |

In Area 5, press left or right while hanging to kick in that direction, or hold to build swing momentum. A control guide appears before the final stage.

5面ではワイヤーでぶら下がっているときに左右キーを押すとキック、長押しするとその方向にスイングの勢いがつきます。開始前に操作説明が表示されます。

A: kick / キック · Z or Space: jump/release / ジャンプ・解除 · X: wire / ワイヤー · C: reel / 巻き取り · S: extend / 伸長 · D: accelerate in Areas 1–4 / 加速 · R: retry / リトライ

Touch controls are available on screen. Tap an eligible anchor to attach directly.

画面上のタッチ操作にも対応。接続可能なアンカーを直接タップできます。

Toggle **HARD** on the title screen (or press H) for 1.3× gameplay speed.

タイトル画面の **HARD** ボタン（またはHキー）でゲーム速度1.3倍に挑戦できます。

## Stages / ステージ

Five stages in total. Discover the factory's secrets as you play!

全5面。工場の仕掛けは遊んでからのお楽しみ！

## Music / 音楽

**Neon Spinback** — Pyxel arrangement.

Each stage features a single musical voice. The music develops as the adventure unfolds.

各面では単音のBGMが流れ、冒険が進むにつれて音楽も展開していきます。

## Specifications / 仕様

240×240 pixels, 16 colors, keyboard and touch controls.

240×240ドット、16色、キーボード・タッチ操作対応。

Tab5 performance depends on the compatible runtime. This release has not been verified on Tab5 hardware.

Tab5での動作速度は実行環境に依存します。本配布版のTab5実機動作は未確認です。

© Layer812 — DENKO SPIN!

[Pyxel User Examples / Pyxel公式作品集](https://kitao.dev/pyxel/user-examples/) · [Back to pyxelM5beta / プロジェクトトップへ](../../README.md)
