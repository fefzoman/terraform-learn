"""Build the offline HTML reader from the ordered lesson metadata and HTML fragments."""
import argparse
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ((1, "Model and execute"), (6, "Own infrastructure"), (11, "Change without loss"),
          (15, "Operate and recover"))
EVIDENCE = (
    "no-op and rejected bytes", "validate, create and no-op", "immediate and deferred reads",
    "normalized key collision", "graph edge and cycle", "rejected contract input",
    "index shift versus keyed deletion", "denied lock and unchanged state", "mock interface and policy result",
    "DEV-only change", "replacement path and action order", "moved address and retained ID",
    "refresh-only versus repair", "two independent failures and green tests", "redacted text versus dummy JSON",
    "receipt rejection and reviewed handoff", "", "checkpoint, retained ID and no-op",
)


def curriculum():
    # Stable ID, intensive week (+ for optional study), title, practical outcome.
    return [
        ('TF01', '5', 'Desired state',
         'Describe the differences between declared, recorded and actual infrastructure.'),
        ('TF02', '5', 'Execution model',
         'Trace init, validate, plan and apply using disposable local resources.'),
        ('TF03', '5', 'Providers, resources and data sources',
         'Pin versions, inspect the lock file and distinguish reads from managed objects.'),
        ('TF04', '5', 'HCL',
         'Use types, expressions, functions, comprehensions and stable for_each keys.'),
        ('TF05', '5', 'Dependency graph',
         'Draw implicit dependencies and inspect ordering, unknown values and cycles.'),
        ('TF06', '5', 'Module contracts',
         'Validate typed inputs, expose useful outputs and test a rejected input.'),
        ('TF07', '5', 'State and identity',
         'Map resource addresses to objects and predict the impact of renaming a key.'),
        ('TF08', '7', 'Remote state and locking',
         'Design a versioned backend and rehearse concurrent-writer handling in an isolated environment.'),
        ('TF09', '7', 'Module composition',
         'Compose networking, IAM, S3, EKS, PostgreSQL and monitoring interfaces. Implement the storage and identity slice first.'),
        ('TF10', '7', 'Environment isolation',
         'Separate DEV and PROD inputs, state ownership and credentials.'),
        ('TF11', '7', 'Lifecycle and replacement',
         'Inspect a replacement plan and explain when lifecycle settings help or hide risk.'),
        ('TF12', '7', 'Import and refactoring',
         'Move an address without recreation. Compare import, moved blocks and a replacement.'),
        ('TF13', '7', 'Drift',
         'Introduce a controlled discrepancy and choose whether to reconcile configuration or actual state.'),
        ('TF14', '7', 'Tests and mocks',
         'Catch an invalid prefix and an overly broad synthetic permission with separate assertions.'),
        ('TF15', '8', 'Secrets and access',
         'Inspect exposure through outputs, plans, logs and state using dummy values only.'),
        ('TF16', '8', 'CI/CD integration',
         'Review a saved plan, gate approval and bind application of the plan to its reviewed inputs.'),
        ('TF17', '+', 'Multi-account infrastructure',
         'Separate provider aliases, assumed roles and state boundaries.'),
        ('TF18', '8', 'State recovery',
         'Recover a disposable state copy and verify the next plan against known resource identities.'),
    ]


def link(row, label=None):
    ident, _, title, _ = row
    return f'<a href="#{ident.lower()}">{escape(label or f"{ident} · {title}")}</a>'


def render(rows):
    week_links = []
    for week in ("5", "7", "8", "+"):
        members = " · ".join(link(r, r[0]) for r in rows if r[1] == week)
        if members:
            week_links.append(f'<li data-full-only="{week == "+"}"><strong>{"Further study" if week == "+" else "Week " + week}</strong>: {members}</li>')
    toc, articles = [], []
    for i, row in enumerate(rows):
        ident, week, title, outcome = row
        slug = ident.lower()
        heading = dict(GROUPS).get(i + 1)
        if heading:
            toc.append(f'</ol><p>{heading}</p><ol>' if toc else f'<p>{heading}</p><ol>')
        toc.append(f"<li>{link(row)}</li>")
        source = (ROOT / "chapters" / f"{slug}.html").read_text()
        task, content = re.fullmatch(r"<!-- task: (.*?) -->\n(.*)", source, re.S).groups()
        excerpt = re.search(r'aria-labelledby="([^"]+)"', content)[1]
        intensive = "" if week == "+" else (
            f'<p class="intensive-only">Intensive week {week}: read <a href="#{excerpt}">the mechanism</a>, '
            f'run <a href="#{slug}-lab">the experiment</a> and stop at its end, before Transfer. '
            f'Carry forward: {EVIDENCE[i]}. <a href="#{slug}-record">Record and continue</a>.</p>')
        local_verified = "" if ident in {"TF09", "TF14", "TF17"} else "<option>Local verified</option>"
        previous = link(rows[i-1], "← Previous") if i else '<a href="#home">← Overview</a>'
        following = link(rows[i+1], "Next →") if i+1 < len(rows) else '<a href="#assessment">Final assessment →</a>'
        articles.append(f'''<article id="{slug}" class="lesson" data-week="{week}">
<header class="hero"><p class="eyebrow">{ident} / {"Further study" if week == "+" else "Week " + week}</p>
<h2 tabindex="-1">{escape(title)}</h2><p><strong>Outcome:</strong> {escape(outcome)}</p>
<p><a href="#{slug}-lab"><strong>Next task:</strong> <span class="task">{escape(task)}</span></a></p>{intensive}</header>
{content}
<form hidden class="tracker" aria-label="{ident} progress">
<h3 id="{slug}-record">Study record</h3><label><input type="checkbox" name="done"> Chapter complete</label>
<label>Lab evidence <select name="lab"><option value="">Not recorded</option><option>Simulated</option>{local_verified}<option>Blocked</option></select></label>
<label>Notes (no credentials or raw state)<textarea name="notes" rows="3" maxlength="4000"></textarea></label></form>
<nav class="sequence" aria-label="{ident} lesson order">{previous}{following}</nav></article>''')
    return f'''<!doctype html>
<!-- Generated by tools/build.py. Edit the lesson metadata in the builder or chapters/*.html. -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Infrastructure as Code · Terraform Fieldnotes</title><link rel="stylesheet" href="assets/course.css">
<script src="assets/course.js" defer></script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><a href="#home">terraform <span>/</span> fieldnotes</a>
<label id="route-control" hidden>Study route <select id="study-route"><option value="full">Full</option><option value="intensive">Intensive</option></select></label>
<button id="theme" type="button" hidden aria-pressed="false">Dark theme</button></header>
<p id="status" class="status" role="status"></p>
<div class="layout"><aside><details id="contents" open><summary>Contents</summary>
<nav aria-label="Course contents"><div id="full-contents">{"".join(toc)}</ol></div>
<ul class="intensive-only">{"".join(item for item in week_links if 'data-full-only="False"' in item)}</ul>
<a href="#assessment">Integrated lab</a></nav></details></aside>
<main id="main" tabindex="-1">
<article id="home"><header class="hero"><p class="eyebrow">Month 2 / Platform engineering</p>
<h1 tabindex="-1">Infrastructure<br>as <em>Code</em></h1>
<p class="lede">Build reusable infrastructure. Change the design without accidentally replacing the objects that carry your data.</p>
<p>For data and platform engineers studying SRE. Bring Git, a shell and basic infrastructure concepts; start with no Terraform knowledge.</p>
<div class="actions"><a class="primary" href="#tf01">Start with TF01 →</a><a id="resume" href="#tf01-lab">Resume: TF01 lab</a></div>
<p id="next-task" aria-live="polite"></p></header>
<details><summary>What to demonstrate in the integrated lab</summary>
<p>Build a local module, test the private storage contract with mocks, then move one resource into a child module. Rehearse recovery using a separate copy.</p>
<p><strong>Pass criteria</strong> · Submit a clean plan after the move, two failing negative cases, passing corrected tests, the dependency diagram and a state recovery record. State which AWS behavior remains untested.</p>
<h2>Intensive blocks</h2>
<ul>
<li><strong>Week 5 — ID and graph:</strong> TF01–TF07. Reuse the TF01 seed through the TF02 execution trace and the TF04 address/key evidence in TF07. Carry the distinction between graph order and readiness to the first diagnosis.</li>
<li><strong>Week 7 — owned changes:</strong> TF08–TF14. Reuse TF09's storage fixture for TF14, TF03's file fixture for TF13, and TF12's moved address for the recovery design. Carry the lock, replacement and mock evidence; do not rerun the labs just to transcribe them.</li>
<li><strong>Week 8 — safe operations:</strong> TF15, TF16, TF18. Use the TF15 exposure test to choose TF16's sanitized handoff, then reuse TF08's writer freeze and TF12's moved ID in recovery. Finish the integrated assessment; TF17 is a full optional drill.</li>
</ul>
</details>
<section class="chapter" aria-labelledby="weeks"><h2 id="weeks">Study order</h2>
<p>Switch Study route to make Contents, Previous, Next and Resume follow that route. The intensive route follows weeks 5, 7 and 8 and skips TF17; a bookmarked optional lesson still opens. Reuse each preceding lab's evidence rather than rerunning shared fixtures for every discussion.</p>
<ul>{"".join(week_links)}</ul></section>
<section class="chapter" aria-labelledby="prepare"><h2 id="prepare">Prepare the lab</h2>
<p>Open this file directly. From the repository root use Bash, Python 3.10+, Git, Make, and Terraform 1.17.3. Use disposable state only. Run <code>make verify</code> for the offline exercises. Use <code>make integration</code> for local resources and mocked AWS tests. Provider installation may require registry access. No lab applies against remote infrastructure.</p>
<p>The tracker records what you observed, not what the browser guesses. Export before moving the folder; local-file storage varies by browser. Notes stay local unless you export them.</p>
<details id="backups" hidden><summary>Progress backup</summary>
<p>Export downloads JSON and shows it below. To restore a backup, paste its JSON. Replacing progress overwrites all current notes, lab status and completion.</p>
<label for="backup-text">Backup JSON</label><textarea id="backup-text" rows="5" maxlength="524288" spellcheck="false"></textarea>
<p class="actions"><button type="button" id="export">Export progress</button><button type="button" id="import">Replace progress from JSON</button></p>
<p id="backup-status" role="status"></p></details>
<noscript><p>Labs and links work without JavaScript. Keep notes manually; the tracker and theme switch need JavaScript.</p></noscript></section></article>
{"".join(articles)}
<article id="assessment"><header class="hero"><p class="eyebrow">Integrated lab</p><h2 tabindex="-1">Preserve the delivery identity</h2></header>
<p>Use your evidence from <a href="#tf06-lab">the local module contract</a>, <a href="#tf14-lab">the private storage mock tests</a>, <a href="#tf12-lab">the child-module move</a>, <a href="#tf16-lab">the receipt gate</a> and <a href="#tf18-lab">isolated recovery</a>. Submit one record that connects the contract, address, plan and repair.</p>
<ol><li>Draw the dependency edges from execution to storage and scoped identity; name which objects stay in separate states.</li>
<li>Save the two distinct negative diagnostics (invalid prefix and widened action) and the corrected test summary. Separate provider schema/mocks from AWS authorization.</li>
<li>Record the plan without a move, the moved-only plan, the clean plan after apply and the unchanged object ID.</li>
<li>Include the TF16 reviewed change summary without plan bytes, JSON values or state, and the two different reasons for refusing the stale and changed plans.</li>
<li>Record the rejected snapshot candidates, selected checkpoint, recovered address and ID, unchanged source, successful next plan and teardown. Name what was never tested in AWS.</li></ol>
<p>Pass only if all five are supported by evidence. Compare the 12:00 delivery with a valid but stale file; explain why the final no-op plan does not imply an on-time interval.</p>
<p>For each unseen case, submit your first check, decision and verification before reading the key: <a href="#tf05-diagnosis">case 1</a>, <a href="#tf10-diagnosis">case 2</a>, <a href="#tf14-diagnosis">case 3</a>, <a href="#tf18-diagnosis">case 4</a>.</p>
<p><a href="#home">Return to curriculum</a></p></article>
</main></div>
<footer>Local course · Synthetic data only · <a href="#home">Curriculum</a></footer></body></html>
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = render(curriculum())
    output = ROOT / "index.html"
    if args.check:
        if output.read_text() != page:
            raise SystemExit("index.html is stale; run make build")
    else:
        output.write_text(page)
