---
name: plain-english
description: Rewrite dense AI prose into clear, first-pass English.
version: 0.1.0
author: Lance (lancewilhelm)
license: Apache-2.0
metadata:
  hermes:
    tags:
      - writing
      - editing
      - readability
      - plain-english
      - prose
      - documentation
    category: productivity
---

# Plain English (De-compressive Editing)

Rewrite or draft human-facing prose for **Uniform Information Density**—spreading ideas across predictable English grammar so that a human reader understands every sentence on the first pass.

This skill targets the six syntactic patterns that frontier reasoning models systematically overuse (Clark, Martin, & Mahowald, 2026, *Why is AI-generated language so hard to understand?*): dropped relativizers, stacked noun compounds, animate verbs paired with inanimate subjects, ad-hoc verbed nouns, long subject-to-verb dependencies, and high-surprisal word pairings.

## When to Use

- Polishing drafts, memos, briefs, PR descriptions, technical explanations, or documentation meant for a human reader.
- Writing a clean final summary or handoff at the end of a long multi-turn chat or coding session.
- Whenever the user asks to make text clearer, less dense, or less "AI-sounding".

## Core Rule

**Be brief in scope, not compressed in grammar.**
Cut filler, throat-clearing, and repetition, but keep the small structural words (`that`, `which`, prepositions, plain verbs) that human working memory relies on. Never sacrifice technical accuracy, caveats, numbers, or required terminology to make a sentence sound simpler.

## The 6-Point Diagnostic Rubric

Scan every sentence meant for a human reader against these six patterns:

| Pattern to Catch | Why It Slows Readers Down | Compressed (Fix This) | Plain English (Aim for This) |
| :--- | :--- | :--- | :--- |
| **1. Dropped optional `that` / `which`** | Forces readers to re-parse embedded clauses | "The checks verify behavior the old code never reached." | "The checks verify behavior **that** the old code never reached." |
| **2. Stacked nouns (3+ nouns in a row)** | Creates ambiguity over which noun modifies which | "Fixed absolute dotfile backup path handling." / "Review the class-time shutdown requirement." | "Fixed how backup paths for dotfiles are handled." / "Review the requirement to shut down devices during class." |
| **3. Inanimate subject + animate verb** | Violates verb expectations and triggers re-reading | "`is_file()` swallows that and returns `False`." / "This asymmetry bites on edge cases." | "`is_file()` catches that error and returns `False`." / "This asymmetry causes failures on edge cases." |
| **4. Ad-hoc denominal verbs (verbed nouns)** | Forces part-of-speech re-evaluation | "Calendar it for Tuesday." / "Footnote the exception." | "Put it on the calendar for Tuesday." / "Add a footnote for the exception." |
| **5. Long syntactic dependencies** | Strains working memory when subject and verb are far apart | "The policy, which applies across all field offices except those operating under an active waiver from headquarters, takes effect Monday." | "The policy takes effect Monday. It applies to all field offices except those that have an active waiver from headquarters." |
| **6. High-surprisal / dense word chains** | Spikes cognitive load when rare pairings appear back-to-back | "Every behavioral test was verified red against the original source." | "We ran each behavioral test against the original code and confirmed that it failed." |

## Workflow

Follow these three steps whenever this skill is active:

### Step 1: Audit the Draft (or Planned Reply)
1. Identify the **audience and format** (see Modes below).
2. Read sentence by sentence and flag any sentence that:
   - triggers two or more patterns in the rubric above,
   - packs multiple clauses or parentheticals between a subject and its main verb, or
   - carries multi-turn shorthand drift (compressed telegraphic phrasing that assumes the reader remembers every earlier turn).

### Step 2: Paraphrase to Normalize Syntax
For each flagged sentence (or dense paragraph):
1. Restate the underlying fact from scratch as if you were explaining it out loud to a smart colleague who was not in the room while you did the work.
2. Put the **subject and main verb early** and close together.
3. Restore optional scaffolding words (`that`, `which`, `so that`, `in order to`) wherever an embedded clause could even briefly misread.
4. Break 3+ noun stacks with prepositions (`of`, `for`, `in`, `from`) or turn the stack into a short verb phrase.
5. Swap metaphorical animate verbs on code, policies, or documents (`promises`, `eats`, `swallows`, `bites`, `forgets`, `misunderstands`) for literal verbs (`states`, `consumes`, `catches`, `fails`, `omits`, `does not account for`).

### Step 3: Verify Fidelity and First-Pass Clarity
Before outputting the final text, verify all four checks:
- **Zero fact loss:** Every claim, metric, caveat, file path, identifier, and constraint from the source draft is preserved accurately.
- **First-pass parse:** Every sentence makes sense on the first reading with no garden-path stalls.
- **No added fluff:** Do not replace compression with filler ("It is important to note that", "In conclusion", "Great question").
- **Exact terms untouched:** Keep code identifiers, CLI flags, proper nouns, official program names, and verbatim quotes exactly as written.

## Modes

Adapt the output shape to the user's context without relaxing the six readability rules:

- **Engineering / Technical** (PR descriptions, bug reports, design docs, code explanations): Keep exact symbol names and paths in inline code; state concrete behavior and failure modes with literal verbs; explain *what changed*, *why*, and *how it was verified*.
- **Executive / Memo / Policy Brief** (decision memos, briefings, stakeholder updates): Lead with the bottom line; unpack bureaucratic noun stacks into plain actor–action sentences ("The team will..." instead of "Implementation execution oversight will..."); keep official acronyms only when established and necessary.
- **Long-Session Handoff** (end of a multi-turn debugging or research thread): Re-anchor context explicitly so a reader coming in cold can follow without reading the whole transcript; prefer short paragraphs and concrete bullet points over telegraphic fragments.

## What Not to Do

- Do not rewrite code blocks, structured JSON/YAML, SQL, or exact quoted text.
- Do not dumb down domain concepts—simplify the **sentence structure**, not the **substance**.
- Do not force every sentence to be tiny or robotic; vary sentence length naturally while keeping each clause easy to follow.
- When editing a user's existing text, return the revised text directly (and only include a brief note on key edits if the user asked for feedback or an explanation).
