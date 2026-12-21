---
name: try-it
description: "Get the current change running so that the user can try it by hand. Verifies it first, then hands over a link and the few things worth checking. Use when the user says let me try it, run it, spin up the dev server, or that they want to test it locally."
---

# Try it

The user wants to feel the change, not to find your bugs. Check what you can first, then hand over only what needs a person.

## 1. Choose the setup

Use the **Run** and **Verify** lines of the project profile (`lance-profile.md` in the folder that `git rev-parse --git-common-dir` prints), or the project's documented launcher.

- Before you reuse a running instance, confirm that it serves this checkout and this version of the code.
- Use synthetic data by default. Use the user's real data only when they ask for it or the profile allows it. Prefer a copy when the change includes a migration or writes to that data. Say which data is in use.
- Do not stop or replace the user's own running instance. Use another port.

## 2. Check it yourself

Start it, open it through the same entry point that the user will use, and perform the changed action. Drive a web page with a headless browser or the harness's own preview, not the user's browser. Use the repo's verify skill when there is one. Look at the result on the screen, not only at the log. If the user will test on a phone, check the small size too, and make sure that the address is reachable from that device.

Fix what you find before you hand it over. If it will not start, fix the setup. If you cannot, name the blocker and give the shortest way around it.

## 3. Hand it over

Leave it running. Reply in this order:

1. **The link, app, or command.** Include a login if it needs one, using test accounts only.
2. **What to try:** two to four steps, each with what should happen. Include only what needs their eyes, their device, their account, or their taste.
3. **What you already checked,** in one or two lines.
4. **What you could not check,** and why.

When the user is finished, or when the work ships, stop what you started and remove the disposable data.

This skill does not commit, merge, deploy, or replace an installed build.
