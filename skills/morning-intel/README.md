# morning-intel

Researches the morning's news on your configured topics, checks claims against primary sources, and lays out a 2–3 page, two-column PDF newspaper ("The Morning Intel") sized for US Letter.

For the full agent instructions, content rules, and notes on scheduling with Hermes, see [`SKILL.md`](SKILL.md).

## Sample Output

Below are both pages of the fictional sample issue ([PDF](examples/sample-issue.pdf) · [HTML](examples/sample-issue.html)):

<p>
  <a href="examples/sample-issue-page-1.png"><img src="examples/sample-issue-page-1.png" alt="Sample issue page 1" width="380"></a>
  <a href="examples/sample-issue-page-2.png"><img src="examples/sample-issue-page-2.png" alt="Sample issue page 2" width="380"></a>
</p>

## Setup

1. **Install the rendering tools.** You need Chrome or Chromium, `poppler-utils` (`pdftoppm`, `pdfinfo`, `pdftotext`), and Python 3.9 or newer. Then run `scripts/install_fonts.sh` in order to install Inter, IBM Plex Serif, and IBM Plex Mono.
2. **Create your config file.** Copy [`references/config.example.yaml`](references/config.example.yaml) to `~/morning-intel/morning-intel.yaml` and fill in your location, commute window, sections, newsletters, and delivery preferences.
3. **Verify the rendering pipeline.** Run the renderer and QA script against the sample issue from the root of this repository:

   ```bash
   python3 skills/morning-intel/scripts/render.py skills/morning-intel/examples/sample-issue.html --pdf ~/morning-intel/test.pdf
   python3 skills/morning-intel/scripts/qa.py ~/morning-intel/test.pdf --html skills/morning-intel/examples/sample-issue.html
   ```

   The QA script should print `PASS`.
4. **Schedule daily runs (optional).** See the "Hermes: scheduling and delivery" section of [`SKILL.md`](SKILL.md). In short: install the gateway as a service (`hermes gateway install`), configure the email gateway (`hermes gateway setup`), and create a weekday job with `--deliver email` alongside a weekend job with `--deliver origin`.

## What Is Included

| Path | Description |
|---|---|
| [`SKILL.md`](SKILL.md) | Skill definition, workflow, content rules, and notes on scheduling with Hermes. |
| [`templates/newspaper.html`](templates/newspaper.html) | Two-column US Letter HTML template with final print CSS. |
| [`scripts/`](scripts/) | Scripts to render HTML to PDF with headless Chrome (`render.py`), check layout QA (`qa.py`), fetch weather from the NWS (`nws_weather.py`), and install fonts (`install_fonts.sh`). |
| [`references/`](references/) | Sourcing rules (`sourcing.md`), example configuration (`config.example.yaml`), and formats for optional inputs (`inputs.md`). |
| [`examples/`](examples/) | Complete sample issue in HTML, PDF, and PNG formats. |
