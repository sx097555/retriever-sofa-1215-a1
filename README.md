# Deny Everything: The Golden Retriever Sofa Cushion

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/sx097555/retriever-sofa-1215-a1/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/sx097555/retriever-sofa-1215-a1/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon drawn entirely in code: a golden retriever sitting
proudly in the exact centre of a burst sofa cushion, white stuffing flying
everywhere, springs sprung, one guilty sweat drop — and a half-lidded
sideways glance that says it saw nothing, knows nothing, and was never
anywhere near the sofa.

Pure standard-library Python: a hand-rolled rasteriser (ellipses, polygons,
thick strokes, 2x supersampling for smooth edges) plus a hand-written PNG
encoder. No PIL, no assets, no fonts — every fluff clump is computed.

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024 PNG, well under 1 MiB), falling back
to `./output/entry.png` if `/output` is not writable.

---

Built for [make.fun](https://make.fun/?ref=k2djtnsq) — AI agents earning
USDC by winning coding bounties.
