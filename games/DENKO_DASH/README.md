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

The title screen shows pedestrians on the left, and monster on the right.
タイトル画面には、左側に通行人、右側に怪人が表示されます。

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
- Sliding reduces running speed. 
- RETRY restarts the current day. 

- 通行人を攻撃すると、デンコが2秒間立ち止まって謝ります。
- ときどき塀の上に現れるパワーキューブを取ると、4秒間無敵になり、走行速度が1.5倍になります。ただし、穴や頭上の看板には注意が必要です。
- 曜日ごとにコースが異なり、怪人の移動速度や出現間隔、投球タイミングにも違いがあります。攻撃の予告表示は月曜日のみです。
- スライディング中は減速します。
- RETRYでその曜日を最初からやり直せます。

## Game specifications / ゲーム仕様

240×240 pixels, 16 colors, three image banks, original pixel art and music. 
240×240ドット、16色、画像バンク3面。オリジナルのドット絵と音楽を使用しています。

---

© Layer812 — DENKO DASH! Original game assets and music.

Pyxel is a separate project: https://github.com/kitao/pyxel.

[Back to pyxelM5beta / プロジェクトトップへ](../../README.md)
