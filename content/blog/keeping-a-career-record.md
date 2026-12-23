Title: One career record, three AI projects, and a list of things I can't claim
Date: 2026-12-23
Slug: keeping-a-career-record
Summary: How my career dossier went from one long document to a private Git repository that three Claude projects share, what broke along the way, and how it keeps AI tools from overstating my experience.

<figure class="post-hero"><img src="/assets/img/blog/career-record-hero.jpg" alt="Abstract navy banner: scattered blank pages flow into one neat stack, and three lines lead from the stack toward three small circles, with an orange compass needle above." width="1376" height="768"><figcaption>Header image generated with Google Gemini.</figcaption></figure>

Ask an AI tool to write about your career and it will happily improve it. "Reviewed" becomes "built". One good week becomes a pattern. Two true facts get joined into a third that never happened.

I use AI tools for a lot of writing about my work, so I needed something for them to be checked against. That's my career record: one private place that holds what I've done, which figures I can use, and what I'm not allowed to say. It started as a document. It's now a Git repository with its own rules, and three separate Claude projects work from it.

## It started as one document

<figure><img src="/assets/img/blog/career-record-timeline.svg" alt="Timeline of the career record in 2026: before August, one document grown from resumes; 5 August, split into one core file and others by subject; August to September, a broken file, stale links and old copies; late October, nine documents; 12 to 13 November, a private Git repository with facts stored as data; 4 December, used to check QuestVector." width="900" height="292"><figcaption>The career record in 2026</figcaption></figure>

It began as raw material for resumes. I was putting together a custom one for each job, and I kept remembering things I'd done that weren't in any of them. Each time, I asked Claude to add them to my portfolio so they'd be there for the next one.

It grew that way, one memory at a time, with more than 20 years of work to draw on. I kept reworking it as well. I corrected wording that had drifted from what I meant. I had the project's instructions rewritten, again and again, to keep the facts real. I asked for improvements based on good practice for applicant tracking systems, the software that screens resumes. Nobody designed it. It was a loop: remember something, add it, correct it, tighten the rules.

By August it was one long document, and its size had become a problem. The tool Claude used to read it would cut off a long file without saying so. A cover letter could be drafted from half of my history and nobody would know.

So on 5 August it was split: a core document that every task reads first, and others by subject, each kept short enough to read in one pass. By late October there were nine.

The most useful part was never the list of achievements. It was the section at the front of the core document, now called Honest Gaps & Boundaries. It says where my experience stops: work I directed but didn't do by hand, tools I've only trained on, titles I never held. Claude has to read it before anything else, because reading the achievements first is how overclaims get written.

## What broke

Splitting one document into nine fixed the reading problem and created new ones.

- **A file that looked empty.** One document became corrupted. Claude's tool reported no error, only an empty file, which looks exactly like a document with nothing in it. It was recovered on 6 August with another program.
- **Links that went stale.** Claude found each document by its ID. Rewriting a document created a new ID, and twice in August the list of IDs wasn't updated to match.
- **Old instructions that won.** Claude's instructions lived in two places: a document, and the project's own settings. In September I updated one and not the other. A later session worked from the old copy and overwrote the new document with the old version.
- **A claim that outlived its correction.** QuestCast, my tool for drafting social posts, had its own summary of my experience. The dossier was corrected in September. QuestCast's copy wasn't, and the old claim stayed there for about a month.

They're all the same problem: more than one copy of the truth, and nothing checking that the copies agree. I've spent years dealing with that in infrastructure. The answer there is version control, one source, and automatic checks, so that's where the record went next.

## Moving it into Git

In November I accepted a new role, and the job search the dossier had been serving was over. That was the right time to rebuild it as something I'd keep. Over 12 and 13 November it moved into a private GitHub repository, and the old documents were frozen.

The facts came out of the prose and into structured files:

- **Roles, dates, teams and figures.** Every figure has a status, such as verified, approximate or recalled, and the status decides whether it can be used in public. A number I only remember is kept for context and never published.
- **Boundaries.** Each rule pairs claims that would be false with the accurate version. One of them covers these projects: never "wrote" or "built", always "specified and directed".
- **Personal projects.** What each one is, how mature it is, and wording that's been checked.
- **Evidence.** New claims wait here until someone has checked them.

The narrative documents are still there. Where they disagree with the structured files, the files win. Every change is a pull request, an automatic check looks for missing fields, bad dates and out-of-date generated files, and nothing is part of the record until I merge it.

## Three projects, three levels of access

I keep three Claude projects, each with its own instructions and its own conversations. They share the record, but not the same rights to it. It's the least-privilege idea I'd apply to any system:

- **The Dossier project owns the record.** It's the only one that changes facts, and only when I say so.
- **The software project can add evidence and nothing else.** When one of my projects reaches a milestone, it files an entry: what changed, what I decided, what Claude proposed, and a link to the commit that proves it. It isn't allowed to edit the record or mark its own entry as accepted.
- **The Mentoring project only reads.** It looks up my background when something about me will be published or shown to a mentee, and a mentee's details never go into the record.

<figure><img src="/assets/img/blog/career-record-access.svg" alt="Diagram of three Claude projects and the career record. The Dossier project changes facts only when Dusten says so, and the software project adds evidence entries with proof; both go through pull requests that Dusten merges into the private Git repository. The Mentoring project only reads the record. The limits are written instructions backed by review." width="860" height="496"><figcaption>What each project may do with the record</figcaption></figure>

The useful part is the gap between filing a claim and accepting it. The software project has every reason to make its own work sound good. So the Dossier project checks each entry against the public code before folding it in, and records why if it turns one down. Then I decide.

I should be clear about how strong these limits are. They're written instructions, backed by review and my merge. They aren't technical barriers between the projects. What protects the record is review: since the initial import, every change has come in as a pull request that I merged.

## What the record feeds

**QuestCast** drafts posts in my voice from a profile file on my own computer. That file includes a short list of experience the posts may draw on, and every line has to trace back to the record. When the profile was rebuilt in October, that check found a line that appeared in none of the dossier documents. Claude had carried it over without verifying it. It's gone.

**QuestVector**, which compares a career history with a job posting, reads three plain text files holding my skills, roles and results. The record has been just as useful for testing it. In December I ran it on five jobs I'd applied for in the past, and each AI-written summary was checked claim by claim against the record. Three of the five had no errors. The other two each contained the same kind of mistake: two true facts from different parts of my career joined into a claim the record doesn't support. QuestVector's own safeguards missed both, because every term in the sentence did appear in my files. I only know because there was something to check against. QuestVector is still labelled a proof of concept because of that result.

**This website** gets its resume the same way, from text drafted from the record and approved by me.

None of this is automatic yet. The repository produces a single data file meant for tools like these, but neither one reads it today. Updating QuestCast's profile or QuestVector's files is still a step done by hand, which means the stale-copy problem from September could happen again. Closing that gap is the next thing worth doing.

## The tool it led to

Looking after this record by hand is where the idea for DossierNexus came from. It's a planned project, with nothing built yet: a desktop tool that helps people turn their own resumes, reviews and project notes into a dossier they can trust. Its requirements come from what I'd learned doing it myself:

- **Every claim shows the passage it came from.** A line nobody can trace shouldn't be in there.
- **Nothing goes in without the person's approval.** Claims they reject stay rejected.
- **Figures are copied, never estimated.** If two sources disagree, both are shown and the person decides.
- **When a source changes, the claims that came from it are checked again.** A correction in one place shouldn't leave an old claim alive in another.

A later version is planned to keep the dossier in Git as well. That idea came straight from my own record.

## What still needs work

- **Evidence piles up.** At the end of November, 15 of the 28 entries were still waiting to be reviewed. Filing is easy; checking takes time.
- **Some facts still live in two places.** The narrative documents repeat details that now belong in the structured files. They're trimmed as they're edited.
- **The instructions are still copied by hand.** Git holds the official version, but pasting it into each Claude project is up to me. That's the same weak spot that caused trouble in September, with a better record of what the right version is.

## If you want to start one

You don't need three AI projects or a repository. A single document will do, if you're strict about what goes in it:

- Write down what you can't claim before you write down what you can.
- Mark every number as verified, approximate or remembered, and publish only the first two.
- Keep one master copy. Treat everything else, resumes included, as something made from it.
- Give AI tools the record to work from, then check what they write against it. Being given the right facts doesn't stop them combining those facts wrongly.
- Save the proof when the work is fresh. It's much harder to find a year later.

And don't wait for a job search. Mine is more useful now that the search is over. It's there for performance reviews, for mentoring, and for posts like this one.

*Claude drafted this post and did most of the work of structuring the record, under my direction and review. QuestCast and QuestVector are personal projects that I specified and directed, with AI-generated code. QuestCast is for personal use, QuestVector is a proof of concept, and DossierNexus is still a plan.*
