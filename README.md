[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/afox63375-maker/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/afox63375-maker/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# Today's News in One Image — Sunday 6 December 2026

A program that draws one newspaper front page (1024×1024 PNG) summing up
the world news of Sunday 6 December 2026: one lead story plus smaller
stories, every one naming its source and the date 6 December 2026.

Python 3.13, standard library only — the PNG encoder is hand-written
(`zlib` + `struct`) and the type is a hand-written 5×7 bitmap font. No
network, no randomness: two runs are byte-identical.

```
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

Stories on the page (each verified against live wire reporting before being
embedded): Modi closes the 61st DGP-IGP conference in Tirupati (PMO);
Gambia counts its marble-ballot votes, results expected Sunday night
(Reuters); the Reko Diq standoff enters its second day, hostages still held
(AP — the attack itself was 5 Dec and is labelled as such); Gukesh must win
Game 10 in Geneva (FIDE); derby Sunday in the Premier League; marathon
Sunday in Shanghai, Valencia and Singapore; India and Angola sign seven
pacts. A DATE CHECK box names the stale stories that were deliberately left
out (F-16 crash, Waltz appointment, Gukesh Game 8, henna UNESCO, Gonzalez
return, KL Rahul, New Asia Forum, WBBL final).
