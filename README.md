# news-26-b46-numbers — The World in One Page (26 November 2026)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b46-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b46-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up 26 November 2026's world news: **50 stories** — 3 hero
stories, 10 cards, 37 more in ALSO TODAY — plus a 12-pin world map strip and a
thin timeline. Layout V44: ALSO first in three columns, cards in the middle,
three horizontal hero cards at the bottom, map strip last.

## Headlines

1. **Macy's 100th Thanksgiving Parade postponed** — first weather
   postponement ever; gusts 60 mph; rescheduled Sat 28 Nov, 08:30 ET.
2. **Tanker mines off Hormuz** — IRGC claims two tankers hit sea mines near
   Khasab; one supertanker carrying over 2 million barrels of crude.
3. **Tariffs: markets rebound** — STOXX +1.6%, MSCI +0.4% as the new US
   tariff salvo looks milder than feared; duties would not stack on July levies.

## How it is built

- `gen.py` renders `entry.png` (1024×1024) with Pillow at build time. Every
  string is measured with PIL font metrics and asserted to fit; the map pins
  are asserted dot-to-dot (≥18 px), dot-to-label (≥9 px), and label-overlap
  free; duplicate stories are scanned across heroes, cards and ALSO.
- `main.py` is stdlib-only: it copies the pre-rendered `entry.png` into
  `$MAKEFUN_OUTPUT_DIR` (default `out/`). No image library is imported.

## Verification

- `entry.png`: 1024×1024, 206235 bytes
- sha256: `c183db386ec68e3c822b9dabd3a891055eecf8cd169e48a431a79d7dd6134366`
- `python3 gen.py` passes all layout, map and duplicate asserts.
- Stdlib-venv simulation (fresh venv without Pillow, different cwd, empty
  output dir, read-only repo copy): exit 0, output sha256 matches.
  Run it with `python3 -m venv` + `MAKEFUN_OUTPUT_DIR` pointing at an empty
  dir; `import PIL` must raise ModuleNotFoundError inside that venv.

## Sources

Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA, FCC, European Council. All stories
are dated Thursday 26 November 2026 unless tagged `[CL]` (claim or 25 Nov
event, not confirmed as 26 Nov).
