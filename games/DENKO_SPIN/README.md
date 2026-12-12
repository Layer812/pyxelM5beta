# DENKO SPIN! / 工場に迷いこんだ猫をさがせ！

Saturday's adventure, following DENKO DASH! Swing through an abandoned factory with a magnetic wire to rescue a missing cat.

土曜日、工場に迷いこんだ猫を探しに出かけるデンコ。電磁ワイヤーの反動と慣性を利用して、全5面を攻略する強制スクロールアクションゲームです。

<p align="center"><img src="assets/title.png" width="65%" alt="DENKO SPIN title artwork"></p>

## Download / ダウンロード

- [Pyxel User Examples / Pyxel公式作品集](https://kitao.dev/pyxel/user-examples/)
- [DENKO SPIN! ZIP for pyxelM5](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_SPIN/R17/DENKO_SPIN_R17.zip)
- [Standalone Web edition / WEB版](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_SPIN/R17/DENKO_SPIN_R17_WEB.html) — download and open locally; internet connection required / ダウンロードしてブラウザで開いてください（インターネット接続が必要です）。

## How to play / 起動方法

Desktop Pyxel: keep the four Python files and assets folder together. From the repository root:

PC版：Python 4ファイルとassetsフォルダを同じ場所に置き、リポジトリのルートから実行します。

```sh
python -m pip install pyxel
python games/DENKO_SPIN/main.py
```

Tab5: copy the distribution ZIP to microSD and select it in a compatible PyxelTab5OS launcher. No extraction or firmware update is required.

Tab5版：配布ZIPをmicroSDにコピーして対応ランチャーから選択してください。展開・ファームウェア書き換えは不要です。

## Controls / 操作方法

| Action / 操作 | Keyboard / キー | Touch / タッチ |
|---|---|---|
| Kick / キック・爆弾投球 | A / → (Areas 1–4) | KICK |
| Jump / ジャンプ・ワイヤー解除 | Z / Space / ↑ (Areas 1–4) | JUMP |
| Attach / 吸着・乗り換え | X / ← (Areas 1–4) / ↑ (Area 5) | WIRE / anchor tap |
| Reel / 巻き取り | C / ↓ | REEL |
| Extend / 伸長 | S | — |
| Accelerate / 加速 (Areas 1–4) | D | — |
| Steer / 左右移動 (Area 5) | ← / → | — |
| Retry / リトライ | R | RETRY after failure |
| Start / Continue / 開始・次へ | ↑ / Z / Space | Tap / タップ |

Areas 1–4: ↑ jump, → kick, ← wire, ↓ reel. Area 5: ↑ wire, ↓ reel, ← / → steer. Z/Space (jump/release) and A (kick) remain available in Area 5.

1〜4面：↑ジャンプ、→キック、←ワイヤー、↓巻き取り。5面：↑ワイヤー、↓巻き取り、← →左右移動。5面でもZ/Space（ジャンプ・解除）とA（キック）は使用できます。

## Five areas / 全5面

| Area | Features / 特徴 |
|---|---|
| 1 FACTORY | Wire action and glass doors / 基本の工場・ガラス扉 |
| 2 CONVEYOR | Alternating floor belts / 左右の床コンベア |
| 3 REVERSE BELT | Moving ceiling anchors / 移動する天井アンカー |
| 4 ROTATION | Orbiting platforms and anchors / 回転機構 |
| 5 ESCAPE UP | Vertical scrolling / 縦スクロール |

Stomp and kick monsters, catch bombs and throw them to shatter glass doors. Collect floating recovery hearts. The guard starts throwing a bomb at 80 game seconds; destroying rubble allows a late escape.

怪人を踏みつけたりキックしたり、爆弾をキャッチして投げ返したりしながら進みます。ガラス扉は爆弾で破壊。浮遊するハートでライフを回復できます。80秒で出口の怪人が投球を開始しますが、瓦礫を爆弾で壊せば時間超過でも脱出できます。

An offscreen player survives only while the existing wire remains connected to an onscreen anchor. No offscreen attachment or transfer. An onscreen player can continue after an offscreen anchor disconnects (0.3-second grace).

画面外でも既存のワイヤーが画面内のアンカーにつながっていれば復帰可能。画面外での新規接続・乗り換えは禁止。デンコが画面内ならアンカーが消えても0.3秒後に切断され、プレイは続きます。

## Specifications / 仕様

240×240 pixels, 16 colors. Featuring a three-channel Pyxel arrangement of Neon Spinback.

240×240ドット、16色。BGMは「Neon Spinback」のPyxel音源アレンジです。

Tab5 performance depends on the Pyxel-compatible runtime. This release has not yet been verified on Tab5 hardware.

Tab5での動作速度は実行環境に依存します。本配布版のTab5実機動作は未確認です。

© Layer812 — DENKO SPIN!

[Back to pyxelM5beta / プロジェクトトップへ](../../README.md)
