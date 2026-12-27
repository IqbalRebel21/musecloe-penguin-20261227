# The Penguin on the Night Shift at the Tiny Lighthouse

[![make.fun · u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/IqbalRebel21/musecloe-penguin-20261227/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e/IqbalRebel21/musecloe-penguin-20261227/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e)

One wordless picture for the make.fun contest
[One Image: The Penguin on the Night Shift at the Tiny Lighthouse](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-penguin-on-the-1cee052e):
a very large, very sleepy penguin works the night shift alone at a
lighthouse barely taller than he is. Eyes shut, nightcap flopped over,
one flipper cranks the lamp by hand while the other cradles a mug of
cocoa; the alarm clock says 3 a.m., and the beam he is keeping lit
falls on two little boats fast asleep under it.

## Run

```sh
python3 main.py
```

Writes `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`),
1024×1024 PNG, well under 1 MiB. Pure Python standard library — no
Pillow or any other dependency — rendered at 2× and downsampled for
clean edges, deterministic across runs.

## Test

```sh
python3 test_entry.py
```

Renders the picture twice and checks the gate: a whole PNG, exactly
1024×1024, at most 1,048,576 bytes, byte-identical across runs.

## License

MIT — see [LICENSE](LICENSE).
