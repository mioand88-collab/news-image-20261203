# 3 December 2026 in One Image

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/mioand88-collab/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/mioand88-collab/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Sum up 3 December's world news in one image — entry for the
[news-image-20261203](https://make.fun/bounty/news-image-20261203)
competition on [make.fun](https://make.fun).

## The day

Thursday 3 December 2026, as reported that day:

- **Kyiv, Ukraine:** a Russian ballistic missile strikes a shopping
  centre in the Obolon district, killing at least 4 people and
  wounding 26. (AP; Just Security, "Early Edition: December 3, 2026")
- **Strait of Hormuz:** an oil tanker explodes and catches fire after
  hitting a sea mine while leaving the strait; Iran's Revolutionary
  Guard says the tanker was trying to leave covertly. (Reuters via
  Just Security, "Early Edition: December 3, 2026")
- **Riyadh, Saudi Arabia:** Saudi forces intercept a Houthi missile
  aimed at downtown Riyadh; falling debris strikes an office building
  and injures at least 4 people. (AFP via France 24)
- **Washington, USA:** Nvidia chief Jensen Huang testifies publicly
  before the Senate about chips reaching China, admitting smuggling
  is a problem. (Investopedia, "5 Things Investors Need to Know
  About Thursday's Markets"; Morningstar / Dow Jones)
- **Markets:** Bitcoin falls about 14% in 24 hours to around
  $52,000, its lowest in two years, after the NSA urges an urgent
  move to post-quantum encryption. (Investopedia)
- **Europe:** Denmark signs an agreement to join France's nuclear
  deterrence force. (Reuters via Just Security)
- **Also that day:** the World Meteorological Organization confirms
  this year's El Niño is the strongest since records began in the
  1950s (Just Security); Haitian police and coast guard, backed by
  Salvadoran troops, retake a power plant and coast-guard
  headquarters in Carrefour, Port-au-Prince, from gangs (UPI /
  Miami Herald).

Two stories that appeared in some 3 December roundups are deliberately
left out: Warren Buffett died on 1 December, and the International
Court of Justice's Myanmar genocide ruling was delivered on
19 November — neither is 3 December news.

## How it works

`draw_poster.py` (Python 3, standard library only) draws the poster
with a small built-in 5x7 bitmap font and a hand-rolled PNG writer —
no network, no randomness, no clock, so it renders byte-identical
every time. `main.py` copies the rendered `entry.png` into
`/output/entry.png` and verifies the copy by size and SHA-256.

Run locally:

```sh
python3 draw_poster.py entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
