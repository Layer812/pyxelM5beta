# DENKO DASH! / いそいで学校へいこう！

<p align="center">
  <img src="img/dds.png" width="46%" alt="DENKO DASH! title screen">
  <img src="img/ddc.png" width="46%" alt="DENKO DASH! gameplay">
</p>

An original retro arcade-style action game made with Pyxel. Race to school from Monday through Friday, dodging monsters and obstacles before time runs out.

月曜日から金曜日まで、怪人や障害物をかわしながら学校へ急ぐ、レトロアーケード風のタイムアタックゲームです。

## Download / ダウンロード

- [Pyxel User Examples / Pyxel公式作品集 — Submission pending / 申請中](https://kitao.dev/pyxel/user-examples/)
- [DENKO DASH! ZIP for pyxelM5](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_DASH/R24/DENKO_DASH_R24.zip)

## How to play / 起動方法

### Desktop Pyxel / PC版

The latest source code is located in this directory. Keep the three Python files and the `assets/` folder together, then run the following commands from the repository root:

PC版の最新版ソースは `games/DENKO_DASH/` 直下にあります。3つのPythonファイルと `assets/` フォルダを同じ場所に置き、リポジトリのルートから以下のコマンドを実行してください。

```sh
python -m pip install pyxel
python games/DENKO_DASH/main.py
```

### Tab5 / PyxelTab5OS

Copy the ZIP file above to your microSD card and select it from a compatible PyxelTab5OS launcher. No extraction or firmware update is required. If using folder mode, extract all files into the same folder and select `main.py`.

上記の配布ZIPをmicroSDカードにコピーし、対応するPyxelTab5OSランチャーから選択してください。ZIPの展開やファームウェアの書き換えは不要です。フォルダ起動の場合は、すべてのファイルを同じフォルダに展開し、`main.py` を選択してください。

## Controls / 操作方法

Touch controls are arranged from left to right: SLOW / JUMP / KICK / SLIDE. Hold SLOW to reduce running speed.

タッチ操作は左から SLOW / JUMP / KICK / SLIDE の順です。SLOWを押している間は走行速度が低下します。

| Action / 操作 | Keyboard / キーボード | Touch / タッチ |
|---|---|---|
| Jump / ジャンプ | ↑ / Z / Space | JUMP |
| Kick / キック | → / X | KICK |
| Slide / スライド | ↓ / C | SLIDE |
| Slow down / 減速 | ← (hold) | SLOW (hold) |

The title screen shows pedestrians on the left, Denko in the center, and monsters on the right.

タイトル画面には、左側に通行人、中央にデンコ、右側に怪人が表示されます。

## Five stages / 全5ステージ

| Day / 曜日 | Time limit / 制限時間 |
|---|---:|
| Monday / 月曜日 | 80 s |
| Tuesday / 火曜日 | 75 s |
| Wednesday / 水曜日 | 70 s |
| Thursday / 木曜日 | 65 s |
| Friday / 金曜日 | 60 s |

- Avoid attacking pedestrians, or Denko will stop to apologize for two seconds.
- Power cubes occasionally appear above walls, granting four seconds of invincibility and 1.5× running speed. Holes and overhead signs remain dangerous.
- Each weekday features a different course. Monsters move at different speeds, appear at irregular intervals, and throw balls at varying times. Attack warnings appear on Monday only.
- Sliding reduces running speed. Tuesday and Thursday provide extra time before the first monster appears.
- RETRY restarts the current day. Clear Friday to unlock the Saturday ending and see your total time against the combined 350-second limit.

- 通行人を攻撃すると、デンコが2秒間立ち止まって謝ります。
- ときどき塀の上に現れるパワーキューブを取ると、4秒間無敵になり、走行速度が1.5倍になります。ただし、穴や頭上の看板には注意が必要です。
- 曜日ごとにコースが異なり、怪人の移動速度や出現間隔、投球タイミングにも違いがあります。攻撃の予告表示は月曜日のみです。
- スライディング中は減速します。火曜日と木曜日は最初の怪人が現れるまで少し余裕があります。
- RETRYでその曜日を最初からやり直せます。金曜日をクリアすると土曜日のエンディングが始まり、全5日間の合計タイム（制限時間の合計は350秒）が表示されます。

## Game specifications / ゲーム仕様

240×240 pixels, 16 colors, three image banks, original pixel art and music. The Saturday artwork reuses an existing image bank. No recorded audio files are used.

240×240ドット、16色、画像バンク3面。オリジナルのドット絵と音楽を使用しています。土曜日の画像は既存の画像バンクを再利用し、録音済みの音声ファイルは使用していません。

## Status / 確認状況

R24 is the completed release. Earlier versions have been reported running on Tab5; R24 has not been independently verified on actual Tab5 hardware. The distribution ZIP uses uncompressed entries, and all seven game files match the original R24 ZIP by CRC. The desktop source differs from the packaged version only in image-loading paths. Previous versions remain in Git history.

完成版はR24です。旧版ではTab5での動作報告がありますが、R24のTab5実機動作は独立した検証を行っていません。配布ZIPは無圧縮形式で、ゲーム用の7ファイルは元のR24 ZIPとCRCが一致しています。PC用ソースと配布版の違いは画像の読み込みパスのみです。旧版はGitの履歴に残しています。

---

© Layer812 — DENKO DASH! Original game assets and music.

Pyxel is a separate project: https://github.com/kitao/pyxel.

[Back to pyxelM5beta / プロジェクトトップへ](../../README.md)
