# The Cowboys Misery Index

**Live:** https://swarmdeepsea.github.io/cowboys-misery-index/

How miserable has it been to be a Dallas Cowboys fan since 2000? This app scores all 32 NFL fanbases on six kinds of pain, from real game and play-by-play data, and lets you reweight them live.

With the default weights the Cowboys rank **#2 of 32** (behind the Chargers). Across all 729 ways to weight the six inputs at 0.5, 1 or 2, they rank #1 in 196, top 3 in 701 (96%), and never lower than #6. Highlights, 2000 to Dec 3, 2026:

| Stat | Cowboys | Note |
| --- | --- | --- |
| NFC title games reached | 0 | Only MIA, CLE, HOU also have 0 |
| Playoff record | 4-10 | 10 trips, 6 one-and-dones |
| Primetime + Thanksgiving losses | 72 | Most in the NFL |
| False-hope seasons | 9 | Won 62.5%+ of first-half games, then 0 playoff wins |
| Blown games | 41 | Led, had an 80%+ win chance, lost |

## What's on the page
- Live league table with weight sliders and presets
- Across all four leagues: Forbes 2025 franchise value vs. final-four trips since 2000 for the 44 NFL, NBA and MLB teams in Forbes' top 50, plus every NFL, NBA, MLB and NHL franchise with zero final-four trips (12 of 124; Dallas is the richest by $5.5B)
- Hope vs. payoff scatter (pregame win chance vs. playoff wins per season)
- Every Cowboys season: spread-implied vs. actual wins, and how it ended
- Every Cowboys game since 2000 as a heatmap, blown games in bright red
- The heartbreak file (biggest blown leads) and losses by division rival

## Metrics
- **Heartbreak**: share of losses where the team led and the nflverse win-probability model had it at 80% or better.
- **Playoff pain**: (one-and-done exits + playoff losses as favourite) per playoff trip, times the square root of trips.
- **False hope**: finished seasons with a 62.5%+ first half and zero playoff wins.
- **Vegas letdown**: spread-implied regular-season wins minus actual wins (spread to win chance: normal curve, sd 13.45).
- **Spotlight losses**: losses kicking off 7pm ET or later, plus Thanksgiving.
- **No payoff**: conference title games (1 each) and Super Bowl wins (2 each), counted against misery.

Each input is z-scored across the 32 teams, weighted, summed, and rescaled 0 to 100. Relocated franchises are merged (STL→LA, SD→LAC, OAK→LV).

## Data sources
- Games, scores, spreads, kickoff times: [nflverse/nfldata `games.csv`](https://github.com/nflverse/nfldata/blob/master/data/games.csv) (Lee Sharpe)
- Play-by-play and win probability 2000 to 2026: [nflverse-data pbp releases](https://github.com/nflverse/nflverse-data/releases/tag/pbp)

## Other leagues
`other_sports.json` holds final-four trips since 2000 (NBA conference finals, MLB LCS, NHL conference finals, NFL conference title games) for all 124 current franchises, and Forbes' 2025 values. NBA, MLB, NHL and Forbes numbers were read from Wikipedia ([NBA conference finals](https://en.wikipedia.org/wiki/NBA_conference_finals), [League Championship Series](https://en.wikipedia.org/wiki/League_Championship_Series), the yearly Stanley Cup playoffs pages, [Forbes' list](https://en.wikipedia.org/wiki/Forbes%27_list_of_the_most_valuable_sports_teams)); `build_other_sports.py` checks the totals (104 NBA, 104 MLB, 99 NHL after leaving out the deactivated Coyotes) and writes the file.

## Rebuild the data
```bash
pip install pandas pyarrow
mkdir -p pbp && for y in $(seq 2000 2026); do curl -sL -o pbp/pbp_$y.parquet https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_$y.parquet; done
curl -sL -o games.csv https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv
python extract.py     # -> pbp_game_summary.csv
python metrics.py     # -> misery.json, misery.web.json
cp misery.web.json misery.json   # the page reads misery.json
python build_other_sports.py   # -> other_sports.json
```

The site is one static `index.html` with no build step.

Built for [poidh bounty #1571](https://poidh.xyz/base/bounty/1571). MIT licensed.
