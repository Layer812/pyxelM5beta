# DENKO DASH! / いそいで学校へいこう！

<p align="center">
  <img src="img/dds.png" width="46%" alt="DENKO DASH! title screen">
  <img src="img/ddc.png" width="46%" alt="DENKO DASH! gameplay">
</p>

An original retro arcade-style scrolling action game made with Pyxel.
月曜日から金曜日まで、怪人や障害物をかわして学校へ急ぐタイムアタックゲームです。

## Download / ダウンロード
- [Pyxel公式作品集 / Pyxel User Examples](https://kitao.dev/pyxel/user-examples/)
- [DENKO DASH! R24 — Tab5 ZIP](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_DASH/R24/DENKO_DASH_R24.zip)
- [Web edition HTML](https://github.com/Layer812/pyxelM5beta/raw/refs/heads/main/games/DENKO_DASH/R24/DENKO_DASH_R24_WEB.html) (download and open locally; internet required for Pyxel Web)
- Latest source / 最新ソース (R24): [main.py](main.py) · [audio.py](audio.py) · [assets.py](assets.py) · [Image assets](assets/)

### Desktop Pyxel / PC版

The latest desktop source is in this directory. Keep the three Python files and the `assets/` folder together. Run the following commands from the repository root:

```sh
python -m pip install pyxel
python games/DENKO_DASH/main.py
```

PC版の最新版ソースは `games/DENKO_DASH/` 直下にあります。Python 3ファイルと `assets/` フォルダを一緒に保持してください。Tab5では上記の配布ZIPを使用してください。

### Tab5 / PyxelTab5OS

Copy the ZIP to the microSD card and select it in a compatible PyxelTab5OS game launcher. The archive contains `main.py` at its root. If using folder mode, extract the files together and select `main.py`. No firmware flash is required.

ZIPをSDカードにコピーして、対応するPyxelTab5OSランチャーから選択してください。フォルダ起動の場合は全ファイルを同じフォルダに展開し、main.pyを選択します。ファームウェアの書き換えは不要です。

### Controls / 操作

Touch controls from left to right: SLOW / JUMP / KICK / SLIDE. SLOW slows Denko while held. The title screen shows pedestrians on the left, Denko in the center, and enemies on the right.


| Action | Keyboard | Touch |
|---|---|---|
| Jump / ジャンプ | ↑ / Z / Space | JUMP |
| Kick / キック | → / X | KICK |
| Slide / スライド | ↓ / C | SLIDE |
| Brake / ブレーキ | ← (hold) | SLOW (hold) |

### Five stages / 全5ステージ

| Day | Deadline |
|---|---:|
| Monday | 80 s |
| Tuesday | 75 s |
| Wednesday | 70 s |
| Thursday | 65 s |
| Friday | 60 s |

Avoid attacking pedestrians: Denko apologizes for 2 seconds. Power cubes occasionally appear above walls. They give 4 seconds of invincibility and 1.5× speed, but holes and overhead signs remain dangerous. Each weekday has a different route. Enemies move at different speeds, appear in irregular groups and throw balls at varying times. Attack warnings are displayed on Monday only. Sliding slows Denko down; Tuesday and Thursday allow extra room before the first monster. RETRY restarts the current day; the Saturday ending shows the total time out of 350 seconds. Clear Friday to unlock the Saturday ending and its original relaxing music.

240×240 pixels, 16 colors, three image banks. The Saturday artwork is loaded into an existing bank only at the ending. No recorded audio files.

## Status / 確認状況

R24 is the completed release. Earlier revisions were reported running on Tab5. R24 has not been independently verified on actual Tab5 hardware. The GitHub ZIP uses stored entries; its seven game files match the original R24 ZIP CRCs. The desktop source tree differs from the packaged version only in image-loading paths. Older versions remain in Git history.

© Layer812 — DENKO DASH! Original game assets and music. Pyxel is a separate project: https://github.com/kitao/pyxel.

[Back to pyxelM5beta / プロジェクトトップへ](../../README.md)
