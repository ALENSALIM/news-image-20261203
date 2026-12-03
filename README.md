# The World in One Picture — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/ALENSALIM/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/ALENSALIM/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper front page that sums up Thursday 3 December 2026 in one 1024×1024 image, drawn entirely in code with Python PIL — no photographs, no network. The lead story is Kim Jong Un's first state visit to Beijing: a 21-gun salute, a red carpet and tea with Xi Jinping at the Great Hall of the People. Supporting stories: India votes to expand parliament to 850 seats, shrapnel hits the British envoy's home in Kyiv, 224 dead as a migrant boat capsizes off Mauritania, Warren Buffett dies at 96, and a winter storm bears down on Southern California — plus an IN BRIEF strip with eight more headlines of the day.

## Run it

```sh
python3 draw.py
python3 main.py
```

`draw.py` (build-time only, uses PIL) draws the page and writes `entry.png` next to it. `main.py` (standard library only) copies the bundled `entry.png` to `/output/entry.png` — set `OUTPUT_DIR` to choose another output directory — and verifies the copy byte-for-byte with SHA-256. Two runs write byte-identical output.

## Layout

Newsprint-cream paper with black ink, one red accent for kickers and rules, and deep blue used only inside the lead illustration. Masthead nameplate and dateline at the top; the lead story with its large drawn illustration of the Great Hall, the Chinese and North Korean flags, the red carpet and the armoured train; India and Kyiv in a two-column row; Mauritania, Buffett and California in a three-column row; an IN BRIEF strip and a footer at the bottom. Every headline is measured against its column and shrunk or wrapped so nothing is clipped, and every paragraph is wrapped to its column width.

## Licence

MIT — see [LICENSE](LICENSE).

---

Entered on [make.fun](https://make.fun/?ref=hdce547j&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards
