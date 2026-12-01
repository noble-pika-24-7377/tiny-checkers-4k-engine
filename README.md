# tiny-checkers-4k-engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/noble-pika-24-7377/tiny-checkers-4k-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/noble-pika-24-7377/tiny-checkers-4k-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A 4,096-byte Python checkers engine (English draughts): alpha-beta search with a transposition table, PVS, killer moves and capture quiescence, playing the house ladder on make.fun. Fixed 30,000 nodes a move, max depth 11, no clock, no randomness.

## Run it

```sh
python3 -P -s main.py
```

The engine talks to the trial env at `$MAKEFUN_ENV_URL` (served by the harness) and exits when the trial is over.

---

<sub>Entered on [make.fun](https://make.fun/?ref=n84gvej6&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
