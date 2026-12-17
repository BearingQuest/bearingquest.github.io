Title: A website for the price of its domain: what GitHub and iCloud cover, and what they leave to you
Date: 2026-12-16
Slug: standing-up-bearingquest-com
Summary: How bearingquest.com runs on GitHub's free hosting with email on an iCloud+ plan I already had, what I decided the site may never do, and what went wrong on the way.

<figure class="post-hero"><img src="/assets/img/blog/standing-up-hero.jpg" alt="Abstract navy banner: a line from a small circle splits in two, one branch leading to a browser window and the other to an envelope, with an orange compass needle between them." width="1376" height="768"><figcaption>Header image generated with Google Gemini.</figcaption></figure>

The only new bill for this website is its domain name. GitHub hosts the pages for free, Cloudflare answers the DNS lookups for free, and email on the domain runs on the iCloud+ subscription I was already paying for. The other cost is time: about 13 hours of mine so far, nearly half of it checking the site against my own security and quality standards.

Plenty of guides cover those steps. This post is about the parts they tend to skip: what free depends on, what can break when a website and email share a domain, and the rules I set for what the site may publish, including my own resume.

## What free depends on

- **Hosting: GitHub Pages, $0.** On GitHub's free plan the repository has to be public, so everything in it can be read by anyone, including its full history. <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits" rel="noopener noreferrer">GitHub's limits</a> are a 1 GB site and a soft 100 GB of traffic a month, and Pages isn't meant for running an online business.
- **DNS: Cloudflare's free plan, $0.**
- **Email: iCloud+ custom email domain, nothing extra.** It comes with any iCloud+ plan. <a href="https://support.apple.com/en-us/102540" rel="noopener noreferrer">Apple allows</a> up to five domains, with up to ten addresses on each.
- **The domain: a yearly renewal.** This is the one real cost, and the one piece everything else depends on. If it lapses, the site and the email both go.

So the domain got the most protection. The account that holds it has two-factor authentication, a lock against transfers, automatic renewal, and DNSSEC, which lets other systems verify that DNS answers for the domain are genuine.

## Getting it live, in the right order

The setup itself is short. The order matters more than the steps, because pointing a domain at GitHub before GitHub knows it's yours leaves a gap someone else could use.

1. **Prove you own the domain.** GitHub gives you a DNS record to add. <a href="https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages" rel="noopener noreferrer">Verifying the domain</a> stops another GitHub user from publishing to it if your site is ever removed or unlinked. Keep the record for good.
2. **Tell GitHub about the domain** in the repository's Pages settings, <a href="https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site" rel="noopener noreferrer">before you change any other DNS</a>.
3. **Point the domain at GitHub.** List each address you need and skip wildcard records, which can be taken over even when the domain is verified.
4. **Turn on Enforce HTTPS** once GitHub offers it. It can take up to a day to appear.
5. **Say who may issue certificates.** One extra DNS record, called CAA, names the certificate authority GitHub uses.

## A website and email on one domain

I bought the domain through Apple, from the Custom Email Domain page in iCloud settings. Apple sells domains <a href="https://developers.cloudflare.com/registrar/account-options/icloud-domains" rel="noopener noreferrer">through Cloudflare</a> and connects the new one to iCloud Mail for you. One purchase gave me the domain, email set up on it, and a Cloudflare account to manage it from. For the website, I added GitHub's records next to Apple's. Buying the domain took ten minutes. Setting up DNS took an hour, because I made mistakes following the instructions. If you already own a domain, iCloud can use that too, but you add the mail records yourself.

That convenience nearly caught me out. I'd always planned to run both a website and email on this domain, but I hadn't told Claude that. When it asked, I said I had no known need for email because I already had a provider, and it took that to mean the domain would never have any. The sensible next step from there was to publish DNS records saying so, because they make it harder for someone to send fake mail in your name: no mail server, no approved senders, reject everything.

On launch day Claude compared that plan with the records already in Cloudflare and found Apple's mail records, there because of how I'd bought the domain. Publishing the "no email" records would have broken the mail Apple had set up. The plan was wrong, the records stayed as they were, and the new ones were never added.

The site and the email use different records on the same domain, so they get along as long as neither change wipes out the other. The lesson is simple: read what's in the DNS zone before you change it, even when you're sure you know.

<figure><img src="/assets/img/blog/domain-two-jobs.svg" alt="Diagram of one domain doing two jobs. A visitor's browser asks Cloudflare DNS where the site is, then connects directly to GitHub Pages, which sends the pages and renews the HTTPS certificate. A mail server asks Cloudflare DNS where email goes, then delivers directly to iCloud Mail. Cloudflare's proxy is off, so pages and email don't pass through it." width="860" height="464"><figcaption>How one domain serves the website and the email</figcaption></figure>

The other DNS choice was to leave Cloudflare's proxy off. Cloudflare can sit in front of a site, but GitHub then sees Cloudflare's addresses instead of its own when it renews the site's HTTPS certificate, and the renewal can fail. It can fail quietly, weeks after everything looked fine. With the proxy off, Cloudflare only answers lookups and GitHub handles the certificate.

## What the site may never do

The first version of the pages came from Figma Make, working from a written brief. It was a good start, and reviewing it before the first commit found real problems: keyboard users couldn't see where they were on the theme switch, the site name in the header was too faint to meet the accessibility standard I'd set, and a project guide described a framework the site didn't use. Claude Code has made the changes since then, under my direction.

Most of my decisions were about limits, and each one is now checked by a test or a required check:

- **It publishes only what's on a list.** One file names every path that may go live. Anything else in the repository stays off the site, and a test fails if a new top-level file hasn't been sorted into "publish" or "don't".
- **It loads nothing from anyone else.** No analytics, trackers, outside fonts or scripts. A content security policy on every page tells the browser to refuse them. GitHub Pages can't send custom security headers, so the policy sits in the page itself, which covers most of what I want but not all of it.
- **It says what it was built with.** The blog is built by Pelican, a Python tool that turns Markdown into pages. Each deploy carries a software bill of materials listing that tool and everything it pulls in.
- **It gets checked after it ships.** A read-only check fetches five live addresses after each deploy and once a day. Tests on my code can't see an expired certificate or a lapsed domain. This can.
- **Every requirement has an answer.** The site has 25 numbered requirements. Twenty-three have tests named after them. The other two can't be tested from the repository, so each has a written note saying how it's checked instead.

<figure><img src="/assets/img/blog/site-change-path.svg" alt="Five steps in a row: a pull request opened by Claude Code or Dependabot; tests, browser tests and security scans; Dusten merges, and nothing merges without him; only files on the publish list are copied; the live site is checked after each deploy and once a day." width="900" height="240"><figcaption>The path every change takes</figcaption></figure>

## Making it easy to read

The other group of features is for the people visiting:

- **Light, dark or automatic.** The site follows your device's setting unless you pick a theme. Your choice is kept in your own browser and goes nowhere else.
- **It works from a keyboard and on a small phone.** Every link and control shows where you are when you tab to it, and no page scrolls sideways on a narrow screen.
- **Text stays readable in both themes.** Contrast is checked against the accessibility standard each time the colors change.
- **The fonts come from the site itself.** Nothing is fetched from a font service, so no font company learns that you visited.
- **The blog has a feed.** Anyone who uses a feed reader can follow new posts. It carries summaries, and the posts are read here.

Tests check most of this on every change. They don't prove the site works well for everyone, but they stop it from quietly getting worse.

## Where the resume comes from

A resume page is the easiest place on a personal site to overstate something, and the hardest to keep accurate. Mine isn't written on the site. It comes from a career record I keep in a separate, private GitHub repository: what I've done, which figures I can use in public, and which claims I must never make.

Claude drafted the About and resume text from that record, I reviewed it, and the approved version was copied into the pages from a single file. Tests now fail if an approved line or figure on the resume changes, or if a phrase I've ruled out appears.

Nothing is published from the record automatically, and only text I've approved leaves it. The weak spot is timing: the site can't tell when the record changes, so refreshing the resume is still a step I have to remember. How that record came together is a story of its own, and I'll tell it in a later post.

## Moving the old posts without rewriting them

My first two posts were on Blogger. This month I moved them here and deleted the old blog. It's tempting to improve old writing on the way through, but those posts record what I knew at the time.

So the original text of each post is kept in the repository, along with a list of every change made to it. A test compares the wording of the published post with the original and fails if it finds a difference that isn't on the list. Two typos were fixed, an audio companion was dropped, and captions now say which images were AI-generated. One post also has a shorter title, with the original noted under its date.

## What went wrong

- **The whole repository was on the site.** When it first went live, GitHub Pages served every file, including the instructions for my AI agent and the tests. The repository is public, so nothing secret was exposed, but none of it belonged on the website. The publish list replaced that setup the same day.
- **The fix looked broken at first.** After the switch, those files still loaded for a few minutes because GitHub was serving cached copies. Checking again once the cache had expired showed they were gone.
- **The first blog page was too loud.** The title and header image were so large that they buried the post. I only saw it once it was live.
- **A requirement was marked done too early.** In November the decisions log said the link between requirements and tests was complete. It wasn't. Doing it properly in December turned up four gaps, and the log now carries the correction instead of a quiet edit.
- **A security test had a hole.** A test that looked for unexpected scripts missed tags written in capitals. GitHub's code scanning caught it before the change was merged, and the test was rewritten.

## What I'd tell someone setting up their own

- Read the DNS records you already have before you add or remove any.
- Protect the domain account first. Everything else sits on top of it.
- Decide what gets published with a list, not by whatever happens to be in the folder.
- Check the live site, not just the code. Certificates and domains expire on their own schedule.
- Keep your career facts in one reviewed place, and have the site copy from it.
- When something was recorded wrong, add the correction. Don't erase the mistake.

*Implementation in this project is AI-generated under my direction and review: I specified and directed the work; Figma Make produced the first version of the pages, Claude Code has made the changes since, and Claude reviewed the plans. bearingquest.com is the showcase for my personal projects.*
