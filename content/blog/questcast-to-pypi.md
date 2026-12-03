Title: A small tool with a full supply chain: provenance, approvals and one human click
Date: 2026-12-02
Slug: questcast-to-pypi
Summary: How a personal CLI that drafts social posts ended up on PyPI with signed builds, a human approval before every upload, no stored publishing token, and a rule that nothing gets posted until I click Post.

<figure class="post-hero"><img src="/assets/img/blog/questcast-hero.jpg" alt="Abstract navy banner with an outlined box, a line through three linked rings to a gateway of vertical lines, and an orange compass needle." width="1376" height="768"><figcaption>Header image generated with Google Gemini.</figcaption></figure>

QuestCast is a small command-line tool. I pick a topic, it finds one recent item through a free AI provider (Groq) or my own list of RSS feeds, and it drafts an X post and a LinkedIn post about it in my voice. It never posts anything by itself. Since late November you can install it with `pip install questcast`.

It's a personal tool with no known users, so why give it the release process of a product? Two reasons. It holds an API key and writes text that goes out under my name, so I want to know exactly what code is running. And the moment something is on PyPI, anyone who installs it is trusting whoever shipped it. I wanted that trust to rest on evidence they can check, not on my say-so.

## From a script to PyPI

<figure><img src="/assets/img/blog/questcast-timeline.svg" alt="Timeline from July to November 2026: 23 July, single script on one subject; August, LinkedIn drafts and topic menu; 20 to 27 October, free provider, RSS and acceptance tests; 27 October to 14 November, package, CI checks, organization move and rename; 23 November, first signed release; 25 to 27 November, iPhone, old names removed, compose links, PyPI." width="900" height="300"><figcaption>QuestCast from July to November 2026</figcaption></figure>

- **July:** a single script that drafted X posts on one fixed subject, using a paid AI API.
- **August:** LinkedIn drafts, a topic menu, and my voice and topics moved into a profile file outside the code.
- **October:** a free provider in place of the paid one, an RSS option, and the first real test suite. The research behind the switch named a Groq model that had already been shut down; Claude Code caught that in its plan by checking Groq's documentation before writing any code.
- **27 October to 14 November:** a proper Python package, required security checks in CI, a move into the BearingQuest GitHub organization, and a rename from XGeneratePosts to QuestCast.
- **23 November:** the first release, with signed build records.
- **25 to 27 November:** iPhone support, the old names removed, posting replaced with compose links, and the first upload to PyPI.

## Who checks the checker

The same AI writing the code and the tests that grade it is a weak control: it can make the same mistake twice. So before the October rewrite, I had a different vendor write the acceptance tests. ChatGPT drafted them from the written requirements alone, without seeing the code. Claude reviewed and patched the draft, and I approved the result: 36 tests. CI fails any pull request that changes them, unless it comes from a branch set aside for that purpose and I approve it.

<figure><img src="/assets/img/blog/who-checks.svg" alt="Diagram of who writes, who checks and who approves: Claude Code writes the code and unit tests, and ChatGPT drafted the acceptance tests; the 36 frozen acceptance tests, Claude in a separate chat, and CI (secret scan, Semgrep, dependency audit, CodeQL, workflow scan) check the work; Dusten approves every merge, release and PyPI upload." width="860" height="520"><figcaption>Who writes, who checks and who approves</figcaption></figure>

The tests needed checking too. Breaking the code on purpose showed that one test still passed with its protection removed: a feed that redirected from HTTPS to plain HTTP was "refused", but only because the plain-HTTP address didn't answer anyway. The test was rewritten to serve a live plain-HTTP feed and prove nothing reached it.

The rest of the checking is layered. Claude Code writes the code and the unit tests. Claude, in a separate chat, reviews every plan and diff against the written requirements. CI runs secret scanning, Semgrep, a dependency vulnerability audit, CodeQL and a workflow scanner on every pull request. I approve every merge, release and upload.

That audit earned its place early. In October it failed on three published vulnerabilities in a library that the optional X-posting route would have pulled in. That route never shipped.

## The chain from tag to PyPI

<figure><img src="/assets/img/blog/release-chain.svg" alt="Five steps from tag to PyPI: release workflow builds and signs; Dusten verifies the draft and publishes; PyPI workflow re-verifies against the tag; protected environment waits for Dusten's approval; Trusted Publishing uploads with no stored token." width="860" height="640"><figcaption>From a tag to PyPI, with two human gates</figcaption></figure>

When I tag a release:

1. **The release workflow builds once.** It produces the wheel and source archive, a software bill of materials, and a signed provenance record for each file, saying which repository, workflow and tag produced it. It stops at a draft release.
2. **I verify while it's still a draft.** `gh attestation verify` checks each file against the release workflow specifically, not just any workflow in the repository. Only then do I publish. My GitHub organization makes published releases unchangeable.
3. **Publishing starts the PyPI workflow.** A read-only job downloads the release files and verifies each record again, this time also requiring that it was made for this exact tag, so a record from an older release can't be reused.
4. **It waits for me.** The upload job runs in a protected GitHub environment that needs my approval, and only for version tags.
5. **It uploads with no stored secret.** PyPI's Trusted Publishing lets GitHub vouch for the workflow with a short-lived token; there's no PyPI password or API token anywhere to steal. PyPI then attaches its own provenance record naming the repository, workflow and environment.

Before the first real upload, the whole path ran against TestPyPI, PyPI's test site, because PyPI never lets a version number be reused. Afterwards I checked that the files on PyPI have the same SHA-256 hashes as the release I'd verified. They do: nothing was rebuilt along the way.

## One human click

QuestCast once had optional code to post to X and LinkedIn directly. It had never been used. When I finally priced it, X's API would have cost $0.20 for every post with a link, and QuestCast's X drafts always carry one. LinkedIn's API needed an approved app I didn't have.

So both went, replaced by compose links. Every draft now comes with a link that opens X's or LinkedIn's own post box with the text filled in. I read it, edit it if needed, and click Post. That made the tool free, and it made it safer: a person stands between every draft and publication, and deleting the API code deleted the only social-media credentials the tool held. (LinkedIn's version of that link isn't documented, so it works today but isn't promised.)

## What a phone found

I wanted to run QuestCast from my iPhone, in a-Shell, a free terminal app with Python. Testing there found three things CI couldn't:

- **The code didn't load.** My Mac runs Python 3.14 and the iPhone app has 3.13. The formatter had rewritten four lines into a newer exception syntax that 3.13 rejects. The fix lowered the minimum version, made the linter target 3.13, and added a 3.13 test run to CI.
- **Success that wasn't.** Opening X sends a-Shell to the background, and iOS then quietly drops the request to open LinkedIn. Python still reported success, and QuestCast said it had opened LinkedIn's post box. On the iPhone it now pauses for me to press Return between the two.
- **A safety check did its job.** The RSS option refuses to read feeds when the phone's XML library is older than the release that fixed some XML parsing attacks, so on the phone I use the provider's own search instead.

Today a Shortcut on my Home Screen asks for a topic, opens LinkedIn with the draft, and puts the X link on the clipboard.

## What I got wrong

- The admin bypass on the PyPI approval stayed on for five days. GitHub ticks "Allow administrators to bypass" by default, and as the organization's admin, that meant a token acting as me could have skipped my own approval. A read-back of the settings caught it; it's off now.
- I verified one release's signatures after publishing it instead of before. The files checked out, but the order matters, so every release since has been verified as a draft.

Both were caught by checking settings and records rather than trusting that a step had been done.

## What I'd tell someone shipping a small tool

- Have a different vendor write the tests that grade your AI's code, and test those tests by breaking the code on purpose.
- Sign your builds, and verify the signer, not just the signature.
- Verify before you publish. Afterwards is too late to change anything.
- Rehearse the steps you can't undo; that's what TestPyPI is for.
- Prefer a short-lived identity to a stored token.
- Keep a person between the draft and the publish button. It's often the cheapest option too.
- Test on the real device. A success return value isn't proof anything happened.

## What it cost

Nothing beyond my existing Claude subscription: Groq's free tier, GitHub's free features for public repositories, and PyPI. And less than 20 hours of my own time across the project. As with the last post, the hours went into reading plans and diffs, verifying releases and making the approvals, not into typing code.

*Implementation in this project is AI-generated under my direction and review: I specified and directed the work; Claude Code wrote the code and Claude reviewed the plans. QuestCast is a personal project in the Bearing Quest project family; it's published on PyPI with no known users.*
