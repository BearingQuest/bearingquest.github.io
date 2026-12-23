# Blog migration: every text change

Each migrated post's text is as published on Blogger (R24). `<slug>-blogger.txt` is the original text
extracted from the Blogger export, one block per line. This table lists every difference between
that text and the post in `content/blog/`. `tests/test_blog.py` applies these rows to the original
text and fails on any line it can't match, so a change that isn't listed here fails the build.
An empty "before" is an addition; an empty "after" is a removal.

Formatting changes that don't alter any words aren't listed: Blogger's HTML became Markdown;
post 2's heading levels were reset so the page has one h1 (its subtitle became an italic
line, its empty headings and its horizontal rules were dropped, its section headings became h2,
and one heading that was really a paragraph became a paragraph); tables sit in a scrolling
wrapper; external links carry `rel="noopener noreferrer"` (a site rule); the images' Blogger links were dropped.

| slug | before | after | reason |
| --- | --- | --- | --- |
| shifting-security-left |  | Originally published on Blogger on 28 October 2026. | Line required by R24. |
| shifting-security-left |  | Diagram generated with Google Gemini. | Added caption naming the tool for an AI-generated image (R19). |
| building-risk-trainer |  | Originally published on Blogger on 11 October 2026 as “What Building a Production App with an AI "Team" Taught Me About the Future of Software”. | Line required by R24; it also keeps the original Blogger title on the page. |
| building-risk-trainer | 🎙️ Audio Companion: The Velocity vs. Governance Debate |  | Audio companion dropped (R24; Dusten, 9 Dec 2026): heading of the audio section. |
| building-risk-trainer | Prefer to listen, or want an outside perspective on the build? This isn’t a monotone text-to-speech reading of the article. It is an AI-generated debate exploring the central tension of this project: Did heavy human governance slow down development, or was it the only reason an autonomous coding agent didn't derail the architecture? The hosts dig into the friction between prompt engineering and tool permissions, the reality of engineering a zero-dollar AWS stack, and where agent autonomy should actually stop. |  | Audio companion dropped (R24; Dusten, 9 Dec 2026): paragraph that only introduced the audio player. |
| building-risk-trainer | Audio Companion: Listen to the companion debate on velocity, cloud ceilings, and agent boundaries: Listen to the Debate (Audio Link) |  | Audio companion dropped (R24; Dusten, 9 Dec 2026): Resources bullet that only linked to the audio file. |
| building-risk-trainer | Figure 1: The multi-vendor AI workflow and human governance pipeline used to build Risk Trainer. | Figure 1: The multi-vendor AI workflow and human governance pipeline used to build Risk Trainer. Image generated with Gemini Notebook. | Added caption naming the tool for an AI-generated image (R19). |
| building-risk-trainer | jobsAI wrote | jobs AI wrote | Typo: the heading ran into the paragraph that follows; they are now a heading and a paragraph. |
| building-risk-trainer | risk patching whatever | risk—patching whatever | Typo: a dash was missing (the post uses unspaced em dashes elsewhere); approved by Dusten, 13 Dec 2026. |
| shifting-security-left | github.com/dustenatx | github.com/BearingQuest | Project's current address (PRD R24 as amended in v1.3; Dusten, 23 Dec 2026). The link text is the address. The old address still redirects. |

## Not in the body text

The title and the link targets aren't part of the extracted text, so the tests don't check this table.

| slug | before | after | reason |
| --- | --- | --- | --- |
| building-risk-trainer | What Building a Production App with an AI "Team" Taught Me About the Future of Software | Building Risk Trainer with an AI team | Site title per Dusten's 19 Nov and 13 Dec 2026 decisions (it matches PRD R24 and the old blog index); the original title stays on the page in the "Originally published" line. |
| shifting-security-left | https://dustenharrison.blogspot.com/2026/10/what-building-production-app-with-ai.html ("last post") | /blog/building-risk-trainer.html | Link between the two posts points to the new page (R25). |
| shifting-security-left | https://dustenharrison.blogspot.com/2026/10/what-building-production-app-with-ai.html ("Previous post") | /blog/building-risk-trainer.html | Link between the two posts points to the new page (R25). |
| shifting-security-left | https://blogger.googleusercontent.com/img/b/…/s1344/shift-left-six-stages.png (link around the image) | none | The image is now a same-origin file; the link to Blogger's copy is dropped (R25). |
| building-risk-trainer | https://blogger.googleusercontent.com/img/b/…/s2752/AI_Engineering_Separation_of_Duties.png (link around the image) | /assets/img/blog/separation-of-duties-workflow.jpg | The image still links to its full-size file, now the same-origin copy (R25). |
| building-risk-trainer | https://github.com/dustenatx/risk-trainer/blob/main/docs/Governing_AI_Agents_in_Risk_Trainer.m4a | none | Link of the dropped audio bullet. |
| building-risk-trainer | https://d13b88u8g6wpqx.cloudfront.net/ (intro paragraph, "Risk Trainer") | https://risktrainer.bearingquest.com/ | Project's current address (PRD R24 as amended in v1.3; Dusten, 23 Dec 2026). The old address still redirects. |
| building-risk-trainer | https://d13b88u8g6wpqx.cloudfront.net/ (Resources, "Live Application") | https://risktrainer.bearingquest.com/ | Project's current address (PRD R24 as amended in v1.3; Dusten, 23 Dec 2026). The old address still redirects. |
| building-risk-trainer | https://github.com/dustenatx/risk-trainer (Resources, "GitHub") | https://github.com/BearingQuest/risk-trainer | Project's current address (PRD R24 as amended in v1.3; Dusten, 23 Dec 2026). The old address still redirects. |
| building-risk-trainer | https://github.com/dustenatx/risk-trainer/blob/main/docs/Governing%20AI%20Agents%20in%20Production.pdf | https://github.com/BearingQuest/risk-trainer/blob/main/docs/Governing%20AI%20Agents%20in%20Production.pdf | Project's current address (PRD R24 as amended in v1.3; Dusten, 23 Dec 2026). The old address still redirects. |
| shifting-security-left | https://github.com/dustenatx (link target; the link text is in the first table) | https://github.com/BearingQuest | Project's current address (PRD R24 as amended in v1.3; Dusten, 23 Dec 2026). The old address still redirects. |

Links to Google Drive and the other sites are unchanged. Links to Risk Trainer and its repository
point to their current addresses (PRD v1.3, 23 Dec 2026).
