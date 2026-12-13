# Portal Projects Submission Draft — FairDraw

**Project name:** FairDraw

**Tagline (21 words):** FairDraw lets giveaway hosts prove fairness: GenLayer validators fetch
entrant evidence, LLM-judge every eligibility rule, and derive winners from
pre-committed seeds.

**Tags (3):** Giveaways · AI adjudication · Creators

**Team:** feishi (solo builder; GitHub nirvana20204)

## Description (~138 words, 4 paragraphs)

Social giveaways run on trust: hosts re-roll until a friend wins, bots flood
entries, and "follow + comment" rules are checked by nobody. A price oracle
cannot read a comment and judge a subjective rule; a centralized reviewer
just relocates the trust.

FairDraw runs the full lifecycle in one Intelligent Contract: the host
publishes prize, rules and a SHA-256 seed commitment; entrants submit a
handle, evidence URL and proof statement; adjudication runs;
the host reveals the seed to draw.

GenLayer validators fetch each evidence page live (`gl.nondet.web.get`) and
an LLM judges all 4 rules (`gl.nondet.exec_prompt`); validators independently
re-judge and must agree on eligible/ineligible before the verdict and its
reasoning are stored on-chain.

The winner is `sha256(seed ‖ eligible ids) mod n` — recomputable by anyone.
Anti-cheat: seed commitment blocks re-rolls, one entry per handle,
prompt-injection-hardened evidence handling, on-chain verdict reasons.

## How to use (reviewer: 1 minute)

1. Open the live demo — the preset "FairDraw Launch Giveaway" loads instantly
   (100 GEN testnet prize, 4 rules, 3 entries already adjudicated).
2. Read the verdicts: `@alice_builds` eligible, `@bob_bots` ineligible
   (0/4 rules), `@carol_codes` eligible — each with its on-chain reasoning.
3. Click **"Reveal seed & pick winner"** — the draw animation lands on the
   winner derived from the revealed seed + eligible list.
4. Click **Enter**, submit handle `@you`, any live evidence URL, and proof
   `I follow @GenLayer. My comment: "hi #FairDraw" — posted by @you`, then
   **Adjudicate with AI validators** to see a fresh verdict.
5. Click **Create draw** to publish your own prize/rules; the seed hash is
   committed before entries open.
6. Verify on-chain: contract `0x14416EfcfDDcF687341A540bA0FEEB5148424093`
   on the Studio explorer; full tx list in `DEPLOYMENT.md`.

## Links (fill at submission)

- Live demo: https://nirvana20204.github.io/fairdraw/
- GitHub: https://github.com/nirvana20204/fairdraw
- Demo video (45s): https://github.com/nirvana20204/fairdraw/blob/main/assets/demo-45s.mp4

## Proof of work

- Contract live on GenLayer Studio (chain 61999):
  `0x14416EfcfDDcF687341A540bA0FEEB5148424093`
- E2E lifecycle executed 2026-12-14: deploy → create_draw → 3× submit_entry →
  3× adjudicate_entry (real LLM verdicts, validator consensus) → pick_winner.
  Tx hashes + verdicts: `DEPLOYMENT.md`, raw data `test-run.json`.
- Original work: contract, Vue 3 frontend, logo/cover/screenshots in `assets/`.

## Why GenLayer is essential

Eligibility is subjective evidence ("did this comment satisfy the rules?") —
no deterministic contract or price oracle can decide it. FairDraw only works
because validators fetch live web evidence and reach consensus on an LLM
judgement via the Equivalence Principle; remove GenLayer and the product
collapses back to trusting the host.
