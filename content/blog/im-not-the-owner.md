Title: "I'm not the owner": what the comments column in a risk register is telling you
Date: 2026-12-29
Slug: im-not-the-owner
Summary: Spreadsheet risk registers collect comments like "why am I assigned this?" They look like notes. They're ownership questions, and you can answer them with the spreadsheet you already have.

<figure class="post-hero"><img src="/assets/img/blog/im-not-the-owner-hero.png" alt="Illustration: a sheet titled Risk Register lists five risks, each with an owner except one highlighted row with a question mark. Beside it, three people say Not mine, What is this? and Why me?" width="1376" height="768"><figcaption>Header image drawn with Claude.</figcaption></figure>

The spreadsheets I've seen used as risk registers usually had a column for comments. These are the kinds of things people wrote in it, next to controls that already had an owner filled in:

- "I'm not the owner."
- "What is this?"
- "Why am I assigned this?"
- "Part of this is mine and part is owned by another team."

A control is something you do to reduce a risk, such as reviewing who has access to a system. In those rows the owner cell had a name in it, so the register looked complete. The next cell over said it wasn't.

This post is about what those comments mean, what to do about them, and how I'm designing for them in a tool of my own.

## A spreadsheet is a good place to start

This isn't a case against spreadsheets. Plenty of companies don't keep a risk register at all, and one in a spreadsheet is far better than none. For a smaller company working toward SOC 2 or another certification, a spreadsheet can be all it needs: everyone can open it, nobody has to be trained, and it costs nothing extra.

The problem in those comments isn't the spreadsheet. A dedicated tool with an owner field can hold the wrong name just as easily.

## One row, up close

Here's an invented example of the kind of row I mean:

<div class="table-scroll" role="region" tabindex="0" aria-label="An invented row from a spreadsheet risk register" markdown="1">

| Risk | Control | Owner | Comments |
|---|---|---|---|
| Former staff keep access to company systems | Remove access when people leave | HR | We tell IT when someone leaves. We don't remove access. Part of this is IT? |

</div>

Sort that sheet by owner and nothing is missing. Count the blank owner cells and you get zero. Any report built from it says every control has an owner.

Now suppose someone leaves. HR sends IT a message and considers its part done. IT sees HR's name on the control and assumes HR would say if something were needed. The account stays open, and both teams can point at the register to explain why it wasn't theirs. The risk is exactly the one the control was written to prevent.

## Why the owner matters so much

Everything else in the row depends on the owner. That's who can say whether the control is working, who gets asked for proof, and who should speak up when things change.

NIST's guidance on risk registers is specific about this. It's written about risk owners, but I think it holds for controls too. <a href="https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8286Cr1.pdf" rel="noopener noreferrer">NIST IR 8286C</a> (section 2.4) expects an owner to know the current conditions and to have the authority to act on them. It also says the assignment should be looked at again from time to time, and gives monthly as an example.

Measure the four comments against that. "What is this?" is an owner without the knowledge. "I'm not the owner" is an owner without the accountability. A name in a cell gives you neither.

## What happens next

Someone has the job of chasing owners. When a comment like that turns up, I've seen that person do one of three things:

- Ask their manager for guidance.
- Ask whoever wrote the comment who they think the owner should be.
- Start asking people they have a good relationship with, who are usually reliable.

All three are reasonable, and all three can work. Look at what they depend on, though: a manager's time, a guess from someone who has just said it isn't theirs, or who you happen to know. Someone new in that job doesn't have that list of people yet. And the answer, when it comes, arrives in a conversation. The register can get a new name in the owner cell with nothing to say why.

## The history is there, but nobody reads it

Many spreadsheets track changes now, and that's useful. But a change history only helps if someone goes looking, whatever tool it's in. In my experience people rarely take the time to confirm that the current values are right, let alone work out what one cell used to say and who changed it.

History answers "what happened?" after somebody suspects a problem. It doesn't ask "is this right?" before the change is saved.

## Four comments, four different problems

I'd read each of those comments as a different fault, because each one needs a different fix:

<div class="table-scroll" role="region" tabindex="0" aria-label="What each comment means and what fixes it" markdown="1">

| The comment | What's wrong | What fixes it |
|---|---|---|
| "I'm not the owner" | Nobody asked. The cell records an assignment, not an agreement. | Ask before the name goes in. |
| "What is this?" | The control isn't described in words its owner understands. | Say who does what, and when. |
| "Why am I assigned this?" | The reason was never written down. | Record why, in a sentence. |
| "Part of this is mine" | One row is really two controls. | Split it. |

</div>

"Part of this is mine" can also mean that one word is covering several jobs. The person who does the work, the person who answers for it and the person who holds the proof can be three different people. "Owner" should mean the one who answers for it. If a register never says so, everyone reads the column their own way.

A better comments column fixes none of these. It would only store the disputes more neatly.

## Trying it on my own tool

I'm working on Bearing Register, an open-source risk register that keeps each record as a small text file in Git, the system software teams use to track changes. It's in development. There's no release, it isn't ready for real use, and scoring, approvals and reports don't exist yet. What it can do is check records against rules, so I ran the leavers example through it.

**First, one shared control.** I listed both teams as the owner:

```text
error BRG-E100 controls/C-0001-report-leavers.yaml:5: A value at `owner` doesn't fit what the field allows.
  Fix: Give the field a value the field reference allows (docs/fields.md).
```

It allows one owning role per control, so a shared control has to be split. Here it is as two:

```yaml
id: C-0001
status: active
title: Report leavers to IT
what_it_does: "HR opens an offboarding ticket before a person's last day."
owner: hr
created: 2026-12-28
```

```yaml
id: C-0002
status: active
title: Disable leavers' accounts
what_it_does: "IT disables a leaver's accounts within one day of the offboarding ticket's end date."
owner: it-operations
created: 2026-12-28
```

The vague control has become two sentences that each team can say yes or no to. The gap between them, the ticket, is now written down as well.

**Next, an owner that doesn't exist.** I assigned the HR control to a "people-team" that nobody had set up:

```text
error BRG-E006 controls/C-0001-report-leavers.yaml:5: The owning role at `owner` isn't defined in roles.yaml.
  Fix: Use a role defined in roles.yaml, or add the role there.
```

That stops typos and departments that were renamed two reorganizations ago. Taking out the description fails too.

**Then the one that matters.** I gave the HR control to IT:

```diff
-owner: hr
+owner: it-operations
```

```text
0 errors, 0 warnings in 2 records checked
```

It passed. The role exists, the description is there, and every rule is satisfied. It's also wrong, and in a real company it's how you get the next "I'm not the owner."

That's the limit of an automatic check, in my tool or any other. It can tell that an owner is named. It can't tell that it's the right one, or that anybody asked them.

## What the design does about it

One thing the design addresses is agreement. When a control names an owner, that owner is shown as proposed until someone in the role says yes. The question goes to them when the control is added, and again if the owner changes.

It won't sit quietly in a field, either. Until someone agrees, the register will keep an open reminder with that role, and if it goes unanswered, their executive gets named on it. A confirmation will also age. After a set time, 12 months by default, the owner is asked again. It's the same kind of reminder planned for an accepted risk that's about to expire.

Controls aren't the only place this matters. These will work the same way:

- **Issues and findings:** who gets the problem fixed.
- **Treatment actions:** who does each piece of the work, which may not be the person who owns the risk.

They're saved with a proposed owner on purpose. A real problem shouldn't go unrecorded while people work out whose it is.

Risks are stricter. A risk always has a confirmed owner, so it never shows one as proposed. A new risk won't go into the register until its owner's role has reviewed it, and a change of owner will wait for the new role to agree.

Accepting a risk is different. That needs someone with the authority to approve it, and it will get a post of its own.

The other thing it addresses is the split. Once "remove access when people leave" becomes two controls, something should still show that they belong together. Here's the second control again, with the planned fields added at the end:

```yaml
id: C-0002
status: active
title: Disable leavers' accounts
what_it_does: "IT disables a leaver's accounts within one day of the offboarding ticket's end date."
owner: it-operations
created: 2026-12-28
owner_confirmed_on: 2026-12-29
follows: [C-0001]
process:
  title: Employee offboarding
  url: https://wiki.example.com/offboarding
```

- **`owner_confirmed_on`** is the date IT agreed. The HR control doesn't have one yet, so HR would show as proposed.
- **`follows`** puts the steps in order: HR's report comes first, then this.
- **`process`** points to the document that explains the whole flow.

The process document explains how the work gets done. The register only records who owns each step, and in what order.

All of this is planned and not built yet. If you ran that record through the tool today, it would reject the new fields as names it doesn't know. Even once it's built, someone can agree without reading. A tool can make sure the question gets asked. It can't make the answer honest.

## What you can do with the spreadsheet you have

None of this needs a new tool, or a planned one:

1. **Read the comments column as a list of open questions.** Look for "not mine", "why" and "what is". Those rows have no owner, whatever the owner cell says.
2. **Mark the owner as "proposed" until they've said yes.** It's an honest status, and it gives you a real count of how many controls are still unowned.
3. **Rewrite the control before you reassign it.** Use the form "this team does this thing by this time". If you can't finish the sentence, you're not ready to ask anyone to own it.
4. **Split anything with two teams in it.** Give each row its own owner, note which row it follows, and link the process document if you have one.
5. **Ask better questions than "is this yours?"** That one invites a no. Try: Who would notice first if this stopped happening? Who can change how it's done? Who would we ask for proof?
6. **Add two columns: "owner confirmed on" and "why this owner".** Start with the oldest dates.

If you only do one, do the second. It stops the register from claiming something nobody agreed to.

The comments were never the problem. They were the most accurate part of the register.

I'll write about scoring and approvals in Bearing Register as they get built. The code and the plan are <a href="https://github.com/BearingQuest/risk-register" rel="noopener noreferrer">on GitHub</a>.

*Claude drafted this post from my experience and under my review. Bearing Register is a personal project that I specified and directed, with AI-generated code. It's in development and has no release or users. The leavers example is invented.*
