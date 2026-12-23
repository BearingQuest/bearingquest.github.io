Title: Shifting Security Left When the Developer Is an AI Agent
Date: 2026-10-28
Slug: shifting-security-left
Summary: Where each control sits when an AI agent writes the code: its own permission rules, the same checks locally and in CI, required checks on the pull request, a daily dependency audit, Dependabot with a cooldown, and an SBOM of what ships.

*Originally published on Blogger on 28 October 2026.*

*How agent guardrails, required checks, a daily dependency audit and an SBOM stop vulnerable code before it ships, when an AI agent writes most of it.*

In my [last post](/blog/building-risk-trainer.html), one lesson stood out: prompt instructions are not security controls. This post picks up there. On my personal projects, Claude Code generates the implementation under my direction and review. It produces code faster than I can review line by line, so security can't depend on me spotting every problem in a diff.

The answer I've settled on is ordinary DevSecOps practice applied to a new kind of developer. Each control sits where code is created or merged, fails closed, and stops the agent before a human has to. Below are the controls in the order code meets them, from the agent's own permissions to the SBOM that describes what ships.

<figure><img src="/assets/img/blog/shift-left-six-stages.png" alt="Six pipeline stages, from the agent’s machine to what ships" width="1344" height="968"><figcaption>Diagram generated with Google Gemini.</figcaption></figure>

The pull request is the hard gate. The layers before it catch problems earlier, and the layers after it watch for what changes once the code has merged.

## On the machine: what the agent is allowed to do

Claude Code reads a committed `.claude/settings.json`, and its deny rules block commands that cross a human gate. That covers merging pull requests, force-pushing, amending or rebasing history, creating tags, `rm -rf` and its flag variants, and edits to frozen acceptance tests and to the settings file itself. Ask rules make the agent prompt before every `git push`, `gh pr` and `gh api` call, and I approve those one at a time. A unit test fails if any rule is removed, so the rules can't quietly erode.

These rules match command text. A script or an unlisted spelling can get past them, so they're a guardrail, not a sandbox, and the project's decisions log says so. The controls in the next sections don't depend on the agent's environment at all.

The agent is pinned too. Claude Code runs on the stable release channel with automatic updates off, and each build session starts by recording its version. A tool that can change underneath you is a dependency like any other.

## In the code: the same checks locally and in CI

Ruff runs with its `S` rules, the flake8-bandit checks for patterns such as `shell=True`, `pickle` loads and hard-coded passwords, as part of `make check`. Dependencies are checked by one command, `make audit`, which runs pip-audit in strict mode against a hashed export of `uv.lock`.

The agent runs the same two commands before it opens a pull request that CI runs after it. A finding shows up while I'm reviewing the plan, not after the push.

## At the pull request: required checks that block the merge

A ruleset on the default branch requires these checks to pass before anything merges:

- **gitleaks** scans the full git history for secrets, using a release binary verified by checksum, with secrets redacted from its output.
- **Semgrep** runs its default rule set in a container image pinned by digest, with metrics off.
- **pip-audit** audits the locked dependencies with the same `make audit` the agent runs locally.
- **CodeQL** runs through GitHub's default setup, and the ruleset's code-scanning rule holds the merge until its results are in.

gitleaks and Semgrep upload results to the Security tab as SARIF. GitHub ignores SARIF suppressions, so a step removes findings I already approved inline before the upload. Each approval has a row in the decisions log with its reason.

The workflows are attack surface too. Every third-party action is pinned to a commit SHA, checkout doesn't keep credentials, and jobs start at `contents: read`. Only the jobs that upload results get `security-events: write`.

## The vulnerability nobody introduced

In five days in October, the required pip-audit check blocked three pull requests that never touched a dependency. Each failed because an advisory was published that day against a version already in the lock file.

<div class="table-scroll" role="region" tabindex="0" aria-label="The three advisories that blocked pull requests" markdown="1">

| Date | Package | Advisory | Severity | In the deployed package? | Pull request blocked |
|---|---|---|---|---|---|
| 24 Oct 2026 | filelock 4.0.12 | CVE-2026-112940, CVE-2026-112913, CVE-2026-112907 | CVSS 7.1 for CVE-2026-112940 | No, dev tooling only | License change |
| 22 Oct 2026 | opentelemetry-api 1.45.0 | CVE-2026-114603 | Medium, CVSS 3.1 5.3 | Yes, a runtime dependency | Scenario content |
| 20 Oct 2026 | certifi 2026.7.22 | GHSA-6q48-6c7w-9gw2 | Critical | No, dev and CI tooling only | Documentation only |

</div>

A lock file goes stale without a single line of code changing. Nobody had to notice these. The ruleset held each merge until the fix landed.

Each fix followed the same procedure in its own pull request:

- A read-only scope check first: who pulls the package in (`uv tree --invert`, with and without `--no-dev`), and whether it's in the built package.
- A lock-only upgrade that stops if any other package moves.
- `make audit` before and after.
- A decisions-log row recording how it was caught and a hedged reachability statement.

For opentelemetry-api, the vulnerable parse path looked unreachable by code inspection, but that wasn't tested and the package ships. So it was upgraded and redeployed anyway. Nothing was dismissed, ignored or skipped.

## Between pull requests: the daily audit

Those three catches depended on someone opening a pull request. A scheduled workflow now runs the same `make audit` on the default branch every day, so a new advisory shows up as a failed run and an email instead of a surprise on the next unrelated change.

It runs at 07:23 UTC, off the hour, because GitHub can delay runs scheduled at the top of the hour. It also accepts a manual trigger and has read-only permissions. One caveat: GitHub disables scheduled workflows in a public repository after 60 days without activity, so a quiet repo can lose this layer without warning. It hasn't found anything yet.

## Supply-chain intake: Dependabot with a cooldown

Dependabot security updates open a fix pull request when an advisory hits a locked package. Weekly version updates cover both the Python dependencies and the GitHub Actions. For actions, Dependabot updates the pinned SHA and its version comment together, so pinning doesn't mean freezing.

Two settings shape the flow. A 7-day <a href="https://docs.github.com/en/code-security/tutorials/secure-your-dependencies/optimizing-pr-creation-version-updates" rel="noopener noreferrer">cooldown</a> waits a week after a release before proposing it, so a compromised release has time to be caught and pulled first. Minor and patch updates are grouped into one pull request per ecosystem, and major versions each get their own.

Every Dependabot pull request runs the same required checks, and I merge it myself; nothing auto-merges. For an action update, I confirm the new SHA matches the commit the official tag points to before I merge.

## Knowing what you ship: the SBOM

The SBOM answers the first question every advisory raises: does this affect what we ship? Two of the three advisories above didn't. certifi was rated Critical, but it was a dev and CI dependency and wasn't in the deployed package. Proving that took a dependency-tree check and a listing of the built package. An SBOM per build turns that investigation into a lookup.

The SBOM is CycloneDX 1.5 JSON from `uv export --format cyclonedx1.5 --no-dev`. It reads `uv.lock` directly, so it needs no extra tool, and `--no-dev` limits it to what ships. A unit test fails if any dev-only tool appears in it. CI generates it on every push to the default branch and keeps it as a workflow artifact named for the commit SHA for 90 days.

uv marks this export as a preview feature, so the decisions log names the fallback, `cyclonedx-py`, if it changes. Unlike the controls above, the SBOM blocks nothing: it informs the decision about what to fix and how fast.

## Findings are inputs to a decision

The CISSP lesson underneath all of this is that a scanner reports and an owner decides. The tools stop the merge; they don't decide the response. Whether a finding is fixed now, scoped as not shipping, or accepted with a reason is my call, and the record of it lives in the decisions log. The agent never dismisses a finding, merges a pull request or approves its own work. Those gates stay with a person.

These controls line up with established guidance:

- <a href="https://owasp.org/Top10/2025/0x00_2025-Introduction" rel="noopener noreferrer">OWASP Top 10:2025</a> added A03, Software Supply Chain Failures, as a category of its own.
- <a href="https://csrc.nist.gov/pubs/sp/800/218/final" rel="noopener noreferrer">NIST SSDF, SP 800-218</a>, has a practice group for responding to vulnerabilities, which is what the fix procedure above implements.
- <a href="https://github.com/ossf/scorecard" rel="noopener noreferrer">OpenSSF Scorecard</a> checks for pinned dependencies, a dependency-update tool and static analysis.

The limits are worth stating. These are personal projects, not regulated products, and the controls reduce risk rather than remove it.

If I were advising a team adopting AI coding agents, I'd start with the required dependency audit on the lock file. It costs nothing on a public repository, and it caught three advisories in five days.

## Resources and credits

- **Companion slide deck:** <a href="https://drive.google.com/file/d/1F-Tzhry_VYiMc35R2P--K5vj3PxgWSGJ/view?usp=sharing" rel="noopener noreferrer">Shifting Security Left When the Developer Is an AI Agent (PDF, 10 slides)</a>
- **Previous post:** [What Building a Production App with an AI "Team" Taught Me About the Future of Software](/blog/building-risk-trainer.html)
- **Source code, workflows and decisions logs:** <a href="https://github.com/BearingQuest" rel="noopener noreferrer">github.com/BearingQuest</a>

**How this was made.** Claude Code generated the workflows, tests and configuration described here in plan-first mode, and I reviewed every plan and pull request and merged each change myself. Claude drafted this post from the repositories' decisions logs and project records, and checked each claim against the code. Gemini Notebook generated the companion slide deck from this post and a verified facts sheet, and Claude checked each slide against both. I reviewed and approved the final text.
