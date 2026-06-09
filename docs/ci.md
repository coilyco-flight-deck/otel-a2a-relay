# CI workflows

Operational notes for the GitHub Actions workflows under `.github/workflows/`.
Each workflow keeps a one-line header comment; the durable detail lives here.

## undraft-and-poke-codex

Codex does not review draft PRs and does not auto-review when a PR leaves
draft. This workflow flips draft PRs to ready-for-review on open and explicitly
mentions `@codex` to trigger a review. The mention is posted via the
`CODEX_SUMMON_TOKEN` PAT because Codex ignores comments posted by the
`github-actions[bot]` identity. For bot-authored PRs it also enables squash
auto-merge so they ship the moment required checks pass.

Requirements:

- The repo setting **Allow auto-merge** must be enabled.
- The `CODEX_SUMMON_TOKEN` repo Actions secret must be set.

## regen-gif-baseline

Regenerates the byte-exact GIF baseline from CI's Linux Pillow build and commits
it back to `main`. Pillow's freetype is per-platform, so the canonical bytes can
only be produced where the test runs (`ubuntu-latest`, x86_64). No untrusted
`github.event` inputs are referenced.

Iterating on this workflow? Run `make gif-fixture-update-ci-replay` (or
`scripts/replay_regen_gif_baseline.sh`) for a local docker replay of the regen
step so the iteration doesn't round-trip through GHA.

## luca-demo

Runs the LUCA-flow demo as a CI gate. Does not consume any `github.event.*`
user-controlled fields in its `run:` blocks - all shell commands are static, so
there is no injection surface.

## codex-review-gate

Converts Codex bot's PR comment into a required check so branch protection can
block auto-merge until the optimistic parser sees the clean phrase.
