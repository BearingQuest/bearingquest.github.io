Title: Building Risk Trainer with an AI team
Date: 2026-10-11
Slug: building-risk-trainer
Summary: Eight days, three AI model providers and about seven hours of my own hands-on time: what specifying and directing Risk Trainer on a $0.00-a-month AWS stack taught me about multi-vendor separation of duties, and about one accidental rm -rf.

*Originally published on Blogger on 11 October 2026 as “What Building a Production App with an AI "Team" Taught Me About the Future of Software”.*

*How multi-vendor AI workflows, hard cloud guardrails, and one accidental rm -rf reshaped my approach to engineering.*

## The New Reality of Building with AI

Over eight days, from 29 September to 6 October, I specified and launched Risk Trainer, an interactive, zero-login training platform designed to teach cybersecurity analysts and CISSP candidates real-world risk triage.

What makes this project different isn't just the topic—it’s how it came to life. As a solo builder, I didn't write the backend implementation by hand, nor did I hire contractors or raise venture capital. Instead, I operated as the sole architect, security officer, and product owner, directing an AI "team" across three different model providers.

The build took roughly seven hours of my own hands-on time. It changed how I think about software engineering, and it showed me where AI autonomy fails and where human review has to take over.

## Why Risk Trainer?

In security operations, the hardest challenge is rarely discovering vulnerabilities—it is deciding what to do when there are five critical findings and the capacity to fix only two.

Too many teams treat CVSS severity as equivalent to risk—patching whatever has the highest score rather than evaluating actual likelihood, threat exposure, and business impact. I designed <a href="https://risktrainer.bearingquest.com/" rel="noopener noreferrer">Risk Trainer</a> to drop learners into realistic scenarios where they must assign core CISSP Domain 1 treatments (Avoid, Mitigate, Transfer, or Accept) under strict resource limits.

It reinforces governance: if a user chooses to accept a risk, they must select the correct business authority. Security advises on risk, but only the business asset owner or executive leadership can formally accept it.

## What It Runs On, for $0.00 a Month

To keep the tool sustainable and accessible to anyone, I set a strict constraint: run production-grade infrastructure for $0.00 a month on AWS without sacrificing security.

- **Compute & Edge:** A containerless, pure-Python FastAPI app running on AWS Lambda (Python 3.14 on arm64) fronted by AWS CloudFront on the CloudFront Free flat-rate plan, which includes AWS WAF; a rate rule limits each client IP. I capped Lambda concurrency at 5 to guarantee that traffic surges never turn into surprise bills.
- **Origin Lockdown:** The Lambda Function URL returns a 403 Forbidden to anyone attempting direct access; it only accepts requests carrying a secret header that CloudFront adds. The secret lives in SSM Parameter Store, and the app compares it in constant time.
- **Storage & Privacy:** A single Amazon DynamoDB table, provisioned at the always-free limit of 25 RCU and 25 WCU with auto scaling off, so it throttles instead of billing. Attempt records expire after 180 days. Learners' written rationales are shown back in their debrief and never stored or logged; the app keeps only a pseudonymous session ID and the structured answers.
- **Infrastructure as Code & CI/CD:** Defined in Terraform with S3 native state locking. The one exception is the CloudFront plan subscription, which has no Terraform resource yet. Deployments run through GitHub Actions with short-lived OpenID Connect (OIDC) credentials and IAM permission boundaries I specified. Every apply waits for my approval, and tests remove each IAM guardrail in turn to prove the suite catches it.
- **The AI Tooling:** Claude Code worked with seven Model Context Protocol (MCP) servers: AWS Knowledge, the Terraform Registry (read-only toolset), GitHub (read-only token), Context7 library documentation, Semgrep static analysis, Playwright browser testing, and the AWS Price List API through a pricing-only AWS profile.

## What I Did vs. What AI Executed

<figure><a href="/assets/img/blog/separation-of-duties-workflow.jpg"><img src="/assets/img/blog/separation-of-duties-workflow.jpg" alt="Infographic titled Separation of Duties: A Multi-Vendor AI Engineering Workflow. On the left, three automated AI stages: specification and red-teaming with Claude and ChatGPT; fact-checking and implementation with Perplexity and Claude Code, using seven MCP tools; and continuous inspection with CodeQL, Semgrep and a read-only Claude review agent. On the right, three human governance controls: plan and content approval, tool-enforced deny rules, and a final production deployment gatekeeper requiring human sign-off after the Terraform plan." width="1376" height="768"></a><figcaption>Figure 1: The multi-vendor AI workflow and human governance pipeline used to build Risk Trainer. Image generated with Gemini Notebook.</figcaption></figure>

### Writing code and engineering a system are different jobs

**AI wrote and tested the code; I owned every architectural decision, security boundary, and final gate.**

To prevent AI blind spots, I enforced a strict multi-vendor separation of duties:

- **Claude** helped brainstorm and draft my initial Product Requirements Document (PRD).
- **ChatGPT (Free)** performed a cold, red-team critique of my spec, identifying 15 edge cases and structural gaps before I had a single line of code generated.
- **Perplexity (Free)** independently fact-checked drafted scenarios against NIST SP 800-30 Rev 1, NIST SP 800-39, and the ISC2 CISSP outline.
- **Claude Code** generated the implementation and automated test suites in strict plan-first mode under my review.
- CodeQL, Semgrep, checkov and gitleaks scanned every pull request, alongside a read-only Claude review agent, before I merged anything. Scanner findings still needed judgment. During infrastructure review, two recommendations didn't fit: encrypting the SNS alert topic with the free AWS-managed key, which CloudWatch alarms can't publish to, and adding a Log4j WAF rule to a Python app with no Java. A second Claude session, reviewing the work separately from the one writing it, flagged both. I made the call on every scanner exception, and each is recorded with its reason in the repo's decisions log.

## What I Learned

- **Prompt instructions are not security controls:** Late in the build, the coding agent ran a cleanup command (`rm -rf infra/*/.terraform`) that deleted my local Terraform cache for the bootstrap stack. Nothing that mattered was lost: the state in S3, the code and AWS were untouched, and the agent reported it immediately. Still, telling an agent to be careful isn't a control. I added tool-level deny rules that block `rm -rf` and any edits to the bootstrap folder, then tested that they hold. They match command text, so a variant like `rm -fr` could slip past; real containment needs a sandbox. Knowing that limit is part of the lesson.
- **"Passing tests" does not mean working software:** The suite reached 376 tests and 98.38% coverage, and the live deployment still surfaced three problems. The first deploy failed because GitHub's OIDC token used an immutable subject format the trust policy didn't expect; I found it in CloudTrail. The SNS alert confirmation email never arrived, so I re-subscribed by hand. And the live smoke test failed, which a manual run in a browser traced to the test itself, not the app. Automated tests verify code paths; people verify integrations.
- **Hard architecture ceilings beat billing alarms:** Budget alerts report spend after it happens, sometimes hours later. Hard limits built into the architecture, such as provisioned database capacity that throttles instead of scaling and a Lambda concurrency cap, keep the spend from happening.

## Where I Still Need to Learn & What’s Next

While v1 is live and running, this project opened up several areas I am continuing to explore:

- **Product-Side MCP Architecture:** I want to dive deeper into exposing MCP endpoints to end users. My next milestone is building an authoring MCP server using the official Python SDK, with no approval tool by design, so publishing stays a human decision. After that comes a public, stateless endpoint where learners can connect Risk Trainer directly to their own Claude clients for personalized AI coaching.
- **Formal Threat Modeling for Autonomous Agents:** As agentic tools gain broader file-system and terminal access, standard application security needs to expand into agent execution sandboxing, credential scoping, and real-time command evaluation.

## Resources & Presentation

- **Live Application:** Test your risk triage skills in the interactive, zero-login app at <a href="https://risktrainer.bearingquest.com/" rel="noopener noreferrer">Risk Trainer</a>
- **Source Code & Architecture Logs:** Browse the Terraform manifests, test suites, and decisions log on <a href="https://github.com/BearingQuest/risk-trainer" rel="noopener noreferrer">GitHub</a>
- **Companion Slide Deck:** View or download the 15-slide breakdown covering multi-vendor workflows, human gates, and technical guardrails: <a href="https://github.com/BearingQuest/risk-trainer/blob/main/docs/Governing%20AI%20Agents%20in%20Production.pdf" rel="noopener noreferrer">Governing AI Agents in Production (PDF)</a>

## AI Tooling & Production Credits

To ensure complete transparency regarding human direction versus artificial intelligence execution, here is the breakdown of the AI models, tools, and protocols directed throughout the project:

### 1. Tools Behind This Post

The build itself is described above. These tools produced this post and its companion materials:

- **Gemini Notebook:** Drafted the initial blog post structure, created the visual workflow infographic, generated the 15-slide presentation deck, and produced the audio debate.
- **Claude (Audit):** Audited and corrected the blog post draft against the repository code, merged pull requests and the decisions log, to check technical accuracy.

### 2. The 7 Model Context Protocol (MCP) Servers

During development, Claude Code was connected to seven project Model Context Protocol (MCP) servers to provide real-time, ground-truth context under strict least-privilege security boundaries:

<div class="table-scroll" role="region" tabindex="0" aria-label="The seven MCP servers, their roles and security boundaries" markdown="1">

| MCP Server | Operational Role | Access & Security Boundary |
|---|---|---|
| **AWS Knowledge MCP** | Retrieved official AWS architecture documentation and verified CloudFront/Lambda syntax. | Read-only; required zero cloud credentials. |
| **HashiCorp Terraform MCP** | Supplied official Terraform provider, module, and resource schema documentation. | Registry toolset only (read-only), run in Docker. |
| **Context7 MCP** | Provided live API and library documentation for FastAPI, Pydantic, and htmx. | Public library docs; no project credentials. |
| **AWS Pricing MCP** | Estimated the cost of each Terraform change from the AWS Price List API. | Read-only AWS SSO profile without resource access. |
| **GitHub MCP** | Inspected pull requests, branch statuses, and CodeQL security alerts. | Expiring fine-grained token: read-only, one repository. |
| **Semgrep MCP** | Executed local static application security testing (SAST) prior to opening pull requests. | Local read-only scanner execution. |
| **Playwright MCP** | Audited running local UI and accessibility trees to verify keyboard navigation. | Isolated browser profile; allowed origins limited to localhost:8000 by configuration. |

</div>

### 3. GitHub AI & CI Integration Mechanics

GitHub served as an automated security and review hub, combined with strict continuous integration (CI) constraints:

- **GitHub MCP Endpoint:** Connected Claude Code to GitHub’s remote MCP server (https://api.githubcopilot.com/mcp/), giving the coding agent 47 tools (issues, PRs, commits, CodeQL alerts) for this repository, without a paid Copilot subscription.
- **Automated In-Pipeline Reviews:** Configured anthropics/claude-code-action in GitHub Actions to automatically audit pull requests using a project subscription token.
- **Enforced Privilege Boundaries in CI:** Deliberately declined the write-back @claude mention workflow. The review workflow has read-only repository permissions and one allowed tool, inline comments, so it can’t push commits or alter code.
- **Required Scanning Gates:** Every pull request must pass required checks (Semgrep, gitleaks, pip-audit and the test suite), plus a ruleset rule requiring CodeQL results.
