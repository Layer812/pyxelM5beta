# DENKO SPIN! / 工場に迷いこんだ猫をさがせ！

Saturday's adventure, following DENKO DASH! Swing through an abandoned factory with a magnetic wire to rescue a missing cat.

土曜日、工場に迷いこんだ猫を探しに出かけるデンコ。電磁ワイヤーの反動と慣性を利用して、全5面を攻略する強制スクロールアクションゲームです。

<p align="center"><img src="assets/title.png" width="65%" alt="DENKO SPIN title artwork"></p>

## Download / ダウンロード

- [Pyxel User Examples / Pyxel公式作品集](https://kitao.dev/pyxel/user-examples/)
- [DENKO SPIN! ZIP for pyxelM5](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_SPIN/R15/DENKO_SPIN_R15.zip)
- [Standalone Web edition / WEB版](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_SPIN/R15/DENKO_SPIN_R15_WEB.html) — download and open locally; internet connection required / ダウンロードしてブラウザで開いてください（インターネット接続が必要です）。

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
| Kick / キック・爆弾投球 | A (← in horizontal stages) | KICK |
| Jump / ジャンプ・ワイヤー解除 | Z / Space | JUMP |
| Attach / 吸着・乗り換え | X | WIRE / anchor tap |
| Reel / 巻き取り | C / ↑ | REEL |
| Extend / 伸長 | ↓ | — |
| Steer / 左右移動 (Area 5) | ← / → | — |
| Retry / リトライ | R | RETRY after failure |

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

R15: An offscreen player survives only while the existing wire remains connected to an onscreen anchor. No offscreen attachment or transfer. An onscreen player can continue after an offscreen anchor disconnects (0.3-second grace).

R15：画面外でも既存のワイヤーが画面内のアンカーにつながっていれば復帰可能。画面外での新規接続・乗り換えは禁止。デンコが画面内ならアンカーが消えても0.3秒後に切断され、プレイは続きます。

## Specifications / 仕様

240×240, 16 colors, three image banks. Music is an automatic three-channel approximation of Neon Spinback from the creator-supplied audio; the original MP3 is not distributed.

## Status / 確認状況

R15 passed 35 targeted host mock tests. Complete playthrough, actual browser and R15 Tab5 hardware verification are pending. R10 ran on Tab5 but was too slow for normal gameplay. The source tree differs from the packaged game only in image-loading paths; the ZIP is stored rather than compressed and its nine game files match the local R15 ZIP by CRC.

R15は35条件の模擬テストに合格。全コース通しプレイ・ブラウザ・R15実機確認は未実施です。R10のTab5実機では速度不足が確認されています。PC用ソースと配布版の違いは画像読み込みパスのみです。配布ZIPは無圧縮方式で再梱包し、ゲーム用9ファイルのCRCは元のR15と一致しています。

© Layer812 — DENKO SPIN!

[Back to pyxelM5beta / プロジェクトトップへ](../../README.md)
