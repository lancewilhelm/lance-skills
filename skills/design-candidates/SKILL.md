---
name: design-candidates
description: "Explore a visual or interaction decision with several working candidates, shown side by side, then refine from feedback. Use when the user asks for mockups, a prototype, options, variations, candidates, or a redesign, when they hint at a new look (it feels dated, make it nicer, a new screen with no design yet), or when a UI decision is open."
---

# Design candidates

The result is a decision. The prototypes are throwaway.

## 1. Name the decision

Say in one line what the candidates will decide, such as "where the status goes and how it moves". Look at the real app first: its screens, components, colors, and spacing, plus any design docs. Note what the user has already accepted or rejected, because those choices still apply.

If the user described one specific design, build that. Do not offer alternatives to a decision that they have made.

## 2. Build three

Build three candidates unless the user gives a number. Each one takes a different approach to the problem and can be described in a few words. Three shades of one idea count as one candidate. Include one quiet option that stays closest to the current app.

- Put them in a scratch folder, outside the source tree, as plain HTML, CSS, and JavaScript, or in the lightest form that shows the idea.
- Use the app's real styles and realistic content, at its real sizes. Include dark mode and a phone width if the app has them.
- Make the interaction work when the decision is about behavior or motion.
- Put them on one page with fixed labels: A, B, C. Never reuse a label for a different design.

### Who builds them

The **Designer** role builds the candidates. Find its model with `../lance-mode/models.md`, which also covers the override in the project profile. If this session already runs on that model, build them yourself. Otherwise delegate the build, and say in one line which model is designing.

Give the designer the decision from step 1, the paths of the real screens and styles, what the user has accepted or rejected, the rules in this step, and the scratch folder to write to. You still do steps 3 to 5 yourself.

If the user asks for several designers, send each one the same brief. Do not show one designer another's work.

## 3. Look, then show

Load the page in a headless browser, or in the harness's own preview, take a screenshot of each candidate, and fix what looks broken. Do not open it in the user's browser unless they ask, because a new tab takes over the window that they are using.

Show the candidates in the conversation with the harness's inline preview, or as images if it has none. For each one, give a line on the idea and a line on what it costs. Then recommend one, and say why.

## 4. Refine

- Turn the feedback into a short list of what to keep, change, and drop. Apply all of it. If a designer built the candidates, send the list to the same designer.
- "More like C" means new variations of C: C1, C2, C3. Keep C visible for comparison.
- **If two rounds miss, stop adjusting.** Write down what the feedback has in common and the assumption that your designs shared. Then offer a new direction, or ask one specific question.
- Prefer removing something to adding something. Most feedback of the form "too busy" or "too heavy" asks for fewer elements.

## 5. Hand off

When the user picks one, restate the decision in a few lines: the layout, the behavior, the states, and what was rejected. If they also asked for it to be built, continue with `../lance-mode/playbooks/feature.md`, and rebuild it with the app's own components. Do not paste prototype code into the app. Compare the finished screen with the chosen candidate before you call it done.
