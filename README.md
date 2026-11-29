[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/chrihh/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/chrihh/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# 29 November 2026: The World in One Page

A make.fun entry for **news-image-20261129** ("Sum up 29 November's world news in one image").

`main.py` is a pure Python 3 standard-library program that draws a
1024x1024 newspaper front page — "The World Ledger" — as a PNG and
writes it to `entry.png` in `MAKEFUN_OUTPUT_DIR` (default `/output`).
No network, no dependencies, deterministic: every run writes the
same bytes.

The page sums up Sunday 29 November 2026:

- **Lead:** a magnitude 5.0 earthquake off the Southern California
  coast rattles Los Angeles; a Delta jet abandons its landing at LAX
  (drawn scene: skyline, cracked tower, the jet going around, and a
  seismograph trace).
- **Gulf:** Saudi defences down Houthi missiles over Riyadh and the
  Eastern Province as OPEC+ meets on 2027 output.
- **Israel:** Netanyahu offers rival Gadi Eisenkot a rotating
  premiership in a unity government.
- **The day in numbers:** Nasdaq +5.6% on the week, Dow +592, Brent
  $95.44, Black Friday online sales $13.1B, Bitcoin $59,000,
  Sensex 83,339.
- **Ukraine** strikes 40 Russian sites in 50 days; **El Niño** floods
  swamp Peru and Ecuador; **sport:** Manchester United lose 4-0 to
  Brentford and Real Madrid fall 2-1 to Alavés.
- Ticker: Macy's parade runs two days late, UK pensions cyber
  attack, Taipei mayor re-elected, United Fidelity Bank seized,
  Japan's births rise for the first time in 11 years, and Princess
  Kate's cancer-recovery film.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~23 KB)
```
