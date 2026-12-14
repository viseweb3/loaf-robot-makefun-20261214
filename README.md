# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

One picture, drawn entirely by code: a tiny earnest kitchen robot that lost a fight with a bag of flour, hoisting its hilariously lopsided first sourdough overhead.

[![make.fun](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/viseweb3/loaf-robot-makefun-20261214/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/viseweb3/loaf-robot-makefun-20261214/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

## Entry

The scene puts the joke centre-frame: one big glowing amber eye squinting with pride under a flour cap, blush and a smug little smile, both arms hoisting a board whose sourdough leans and sags over the right edge, crumbs escaping. The apron carries a flour handprint; the tipped flour bag, mixing bowl and rolling pin on the counter tell the story of the fight. Warm morning kitchen around it — arched window, shelf jars, bunting, hanging plant — kept simple so the robot and loaf read at a glance.

## Run

```bash
python3 main.py
```

Pure standard library: a small scanline raster engine (filled shapes, alpha blending, 2x supersampling) draws the picture and writes a 1024x1024 PNG to `/output/entry.png`, asserting the 1 MiB gate before finishing. No external assets.
