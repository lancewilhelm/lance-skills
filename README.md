# lance-skills

Agent Skills I use across [Hermes Agent](https://github.com/NousResearch/hermes-agent),
Claude Code, Codex, and Antigravity. Each folder is one skill in the open
[Agent Skills](https://agentskills.io/specification) layout: a `SKILL.md` with YAML
frontmatter, plus optional `references/`, `templates/`, `scripts/`, `assets/` and
`examples/` folders.

| Skill | What it does |
|---|---|
| [`morning-intel`](skills/morning-intel/README.md) | Researches the morning's news on your topics, checks it against primary sources, and lays it out as a 2–3 page, two-column PDF newspaper, "The Morning Intel". Includes a template, rendering and QA scripts, an NWS weather helper, and a sourcing playbook. See its [README](skills/morning-intel/README.md) for sample pages and setup steps. |
| [`plain-english`](skills/plain-english/SKILL.md) | Prompt-only editing and drafting skill that rewrites dense AI prose into clear, first-pass English using six psycholinguistic readability rules from Clark, Martin, & Mahowald (2026). No scripts or external dependencies; works across agent harnesses or as a standalone prompt. |

### The lance-mode stack

`lance-mode` sizes a task, picks a playbook or a skill, and applies a set of principles. The other skills also work without it. Install them together, because they share `lance-mode/models.md`.

| Skill | What it does |
|---|---|
| [`lance-mode`](skills/lance-mode/SKILL.md) | The router: task levels, principles, playbooks, and reply style. |
| [`setup-lance-mode`](skills/setup-lance-mode/SKILL.md) | Records how a repo delivers, checks, runs, verifies, and releases, and which models to use for roles such as mockups, in a private file inside `.git`. Run it once per project. |
| [`ship`](skills/ship/SKILL.md) | Commit, push or open a PR, get CI passing, merge, clean up, and watch the build. |
| [`release`](skills/release/SKILL.md) | Choose a version, write the notes, publish, and confirm the artifacts. |
| [`try-it`](skills/try-it/SKILL.md) | Verify a change, then leave it running for a person to try. |
| [`design-candidates`](skills/design-candidates/SKILL.md) | Compare several working mockups, then refine the chosen one. |
| [`panel`](skills/panel/SKILL.md) | Ask models from several vendors independently, then give one verdict. |
| [`where-are-we`](skills/where-are-we/SKILL.md) | Compare the plan with what exists, and recommend the next step. |
| [`cleanup`](skills/cleanup/SKILL.md) | Find the branches and worktrees whose work already landed, and remove them locally and on GitHub. |

To link the stack into Claude Code, Codex, and Antigravity:

```bash
scripts/install.sh --dry-run   # show what would change
scripts/install.sh             # link, or change nothing if a skill with that name exists
scripts/install.sh --replace   # back up whatever is in the way, then link
```

After an edit, run `python3 scripts/check.py`. It confirms that every path and principle that the skills name exists. After an edit to `cleanup`, also run `python3 scripts/test_cleanup.py`, which tries it on a throwaway repo.

The principles and playbooks are adapted from [pstack](skills/lance-mode/CREDITS.md) by Lauren Tan (MIT).

## Install in Hermes

Pick one. Replace `<skill>` with `morning-intel` or `plain-english`. All commands are from the Hermes docs (links below).

```bash
# 1. From GitHub, by path (works with this repo layout)
hermes skills install lancewilhelm/lance-skills/skills/<skill>

# 2. From a raw SKILL.md URL (copies SKILL.md plus every file it names under
#    references/, templates/, scripts/, assets/, examples/)
hermes skills install https://raw.githubusercontent.com/lancewilhelm/lance-skills/main/skills/<skill>/SKILL.md

# 3. Local copy
mkdir -p ~/.hermes/skills/productivity
cp -r skills/<skill> ~/.hermes/skills/productivity/
```

Or point Hermes at a checkout of this repo with `skills.external_dirs` in `~/.hermes/config.yaml`.

A tap (`hermes skills tap add lancewilhelm/lance-skills`) looks under `skills/` by default, which is where this repo keeps its skills.

New sessions see the skills as `/morning-intel` and `/plain-english`. In a running session use `/reset`.

## Set up plain-english

No dependencies or scripts are required. Copy `skills/plain-english/` into your harness skills directory (`~/.hermes/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, or `~/.gemini/config/skills/`), or paste the body of [`SKILL.md`](skills/plain-english/SKILL.md) directly into a standalone system prompt or custom assistant.

## Set up morning-intel

Requires Chrome or Chromium, `poppler-utils` (`pdftoppm`, `pdfinfo`, `pdftotext`), Python 3.9+, and the bundled font installer. See the [`morning-intel` README](skills/morning-intel/README.md) for sample pages, step-by-step setup, and verification commands, or read [`SKILL.md`](skills/morning-intel/SKILL.md) for the full agent instructions and scheduling details.

## Sources

- Agent Skills specification: https://agentskills.io/specification
- Hermes skills guide: https://github.com/NousResearch/hermes-agent/blob/main/website/docs/guides/work-with-skills.md
- Hermes CLI reference (`hermes skills install`, taps, `hermes cron`): https://github.com/NousResearch/hermes-agent/blob/main/website/docs/reference/cli-commands.md
- Creating skills (frontmatter, `metadata.hermes.config`, blueprints): https://github.com/NousResearch/hermes-agent/blob/main/website/docs/developer-guide/creating-skills.md
- Skill authoring standard (description ≤ 60 characters, author format, platforms): https://github.com/NousResearch/hermes-agent/blob/main/optional-skills/software-development/hermes-agent-skill-authoring/SKILL.md
- Cron jobs and delivery targets: https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/cron.md
- Email gateway: https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/messaging/email.md
- NWS API: https://www.weather.gov/documentation/services-web-api
- Psycholinguistic basis for `plain-english`: Clark, Martin, & Mahowald (2026), *Why is AI-generated language so hard to understand?* — https://arxiv.org/abs/2610.29162

Checked against Hermes Agent `main` at commit 6bb377a51 on 2026-10-30.

## License

Apache License 2.0. See [LICENSE](LICENSE).
