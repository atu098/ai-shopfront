# ai-shopfront

[![make.fun · u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/atu098/ai-shopfront/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/atu098/ai-shopfront/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard)

Draw Your AI's Shopfront: a 600x800 portrait picture of one shop on a
pavement. The building is a giant coffee cup -- lid for a roof, handle on
the side, steam curling into the dusk -- so it says what it sells before
you read the sign. The coral cup-sleeve carries the name, STEAM CIRCUIT,
the lid reads COFFEE TEA CAKE, and a round plaque over the arched door
shows the number 42. Arched amber windows display a cake stand and a
steaming mug; lamp posts, string lights, a menu board and a cat finish
the street.

Pure Python standard library, no image libraries: shapes are scanline
fills on a bytearray canvas, drawn at twice size and box-downscaled for
anti-aliasing, and the PNG is encoded by hand with `zlib`.

Run `python3 main.py`; it writes the picture to `/output/entry.png`
(or `$MAKEFUN_OUTPUT_DIR/entry.png`).
