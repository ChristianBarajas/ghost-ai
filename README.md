<div align="center">

<img src="assets/ghost-logo.png" alt="GHOST Logo" width="560">

# GHOST

### Self-Programming Personal Software

**Observe. Learn. Automate.**

GHOST is an experimental AI agent that explores a simple idea:

> **What if software could learn how you work instead of requiring every workflow to be programmed manually?**

GHOST converts natural-language requests and workflow demonstrations into reusable capabilities that can be selected, executed, verified, remembered, and evaluated over time.

**Software that learns how you work.**

</div>

---

## What GHOST Does

Traditional automation usually looks like this:

```text
DEVELOPER DEFINES WORKFLOW
          ↓
DEVELOPER WRITES AUTOMATION
          ↓
SOFTWARE REPEATS IT
```

GHOST explores a different model:

```text
USER DEMONSTRATES A TASK
          ↓
GHOST IDENTIFIES THE INTENT
          ↓
REUSABLE BEHAVIOR IS GENERALIZED
          ↓
A STRUCTURED SKILL IS PROPOSED
          ↓
USER APPROVES IT
          ↓
SKILL BECOMES PART OF GHOST
          ↓
FUTURE REQUESTS CAN USE IT
```

The goal is not to memorize exact clicks.

The goal is to understand:

> **What was the user trying to accomplish, and what reusable workflow can accomplish it again?**

---

# Current v0.3 Capabilities

GHOST currently supports:

- natural-language task routing
- LLM-based intent understanding
- structured variable extraction
- missing-input detection
- resumable multi-turn execution
- reusable semantic skills
- browser workflow execution
- web research
- webpage content extraction
- local software-project verification
- persistent execution memory
- outcome verification
- workflow learning from demonstrations
- approval-gated learned skills
- dynamic skill discovery
- experience-aware routing
- skill reliability evaluation
- execution failure diagnosis

The current agent loop is:

```text
NATURAL-LANGUAGE REQUEST
          ↓
UNDERSTAND INTENT
          ↓
SELECT SKILL
          ↓
EXTRACT VARIABLES
          ↓
MISSING INFORMATION?
      ↙           ↘
    YES            NO
     ↓              ↓
 ASK USER        EXECUTE
     ↓              ↓
   RESUME         VERIFY
      ↘            ↙
          MEMORY
            ↓
    EXPERIENCE + HEALTH
```

---

# Natural-Language Agent Routing

Users do not manually select internal workflows.

A request such as:

```text
Check if ~/Desktop/ghost is healthy
```

can be interpreted as:

```text
skill:
verify_project

variables:
project_path = ~/Desktop/ghost
```

Another request:

```text
What is reinforcement learning?
```

routes to:

```text
research_topic
```

And:

```text
Search the web for the best hardcore bands in 2026
```

routes to:

```text
web_search
```

The router returns structured information including:

```text
selected skill
routing confidence
extracted variables
missing variables
reason for selection
```

The LLM acts as the reasoning layer.

```text
LLM = BRAIN

EXECUTORS = HANDS
```

The model determines **what capability matches the task**.

The runtime determines **how that capability is safely executed**.

---

# Experience-Aware Routing

GHOST does not treat every skill as equally proven.

Execution history is converted into experience metrics such as:

```text
runs
successful runs
verified runs
failures
success rate
verification rate
```

GHOST then classifies its experience with each skill.

Possible health states include:

```text
untested
promising
reliable
unstable
unreliable
```

Experience confidence can also be:

```text
none
low
medium
high
```

This prevents misleading conclusions such as:

```text
2 / 2 successful
= 100%
= automatically more trustworthy
```

than:

```text
6 / 7 verified
= 85.7%
= much more execution evidence
```

A skill with only a few successful runs may be classified as:

```text
promising / low confidence
```

while a repeatedly verified capability can become:

```text
reliable / high confidence
```

Semantic fit still comes first.

A new or untested skill can still be selected if it is clearly the correct capability for the request.

Experience is evidence — not a replacement for understanding user intent.

---

# Multi-Turn Execution

GHOST does not invent missing information simply to force execution.

For example:

```text
Check if my project is healthy
```

GHOST can determine:

```text
skill = verify_project
```

while also recognizing:

```text
missing = project_path
```

Instead of guessing, it pauses.

```text
UNDERSTAND
    ↓
SELECT SKILL
    ↓
MISSING INPUT
    ↓
ASK USER
    ↓
RECEIVE INPUT
    ↓
RESUME SAME SKILL
    ↓
EXECUTE
    ↓
VERIFY
    ↓
REMEMBER
```

The task does not need to be routed from scratch after the missing value is supplied.

---

# Learning Skills From Demonstrations

One of GHOST's central features is learning reusable workflow candidates from multiple examples.

Example demonstrations:

```text
Demonstration 1

navigate → https://example.com
extract  → useful_content
```

```text
Demonstration 2

navigate → https://www.python.org
extract  → useful_content
```

The URLs differ.

The intent does not.

GHOST can infer that the changing value should become:

```text
url
```

and generate:

```text
Skill:
read_website_content

Variable:
url

Steps:
navigate → {{url}}
extract  → useful_content
```

Instead of memorizing:

```text
open example.com
```

the learned behavior becomes:

```text
open whatever URL the user supplies
```

---

# Approval-Gated Learning

GHOST does not silently trust AI-generated executable workflows.

Learning follows:

```text
DEMONSTRATIONS
      ↓
AI GENERALIZATION
      ↓
VARIABLE DISCOVERY
      ↓
SEMANTIC STEPS
      ↓
VALIDATION
      ↓
SKILL CANDIDATE
      ↓
USER APPROVAL
      ↓
PERSISTED SKILL
```

The AI proposes.

The runtime validates.

The user approves.

Only then does the capability enter the active skill library.

---

# A Skill GHOST Actually Learned

`read_website_content` was generated from demonstrations rather than manually added as a special router rule.

It accepts:

```text
url
```

and executes:

```text
navigate → {{url}}
extract  → useful_content
```

Later, a completely new request such as:

```text
Open https://example.com and read the useful content
```

can automatically:

```text
understand intent
      ↓
discover available skills
      ↓
select read_website_content
      ↓
extract the URL
      ↓
execute the learned workflow
      ↓
extract webpage content
      ↓
verify success
```

This demonstrates the core GHOST learning loop:

> **A capability can be learned, persisted, discovered, selected, and executed later from a new natural-language request.**

---

# Semantic Skills

Literal browser recordings are fragile.

A traditional recording might look like:

```text
scroll 965 pixels
click element #438
wait
scroll 320 pixels
click exact link
```

GHOST instead represents intent semantically:

```text
input   → search_input
submit  → search_input
select  → relevant_result
open    → external_source
extract → useful_content
```

or:

```text
navigate → {{url}}
extract  → useful_content
```

The skill describes:

```text
WHAT should happen
```

while the executor determines:

```text
HOW to make it happen
```

This separation makes workflows more reusable than raw interaction recordings.

---

# Current Skill Library

GHOST v0.3 currently contains four active skills.

## `research_topic`

Research an informational topic by searching the web, selecting a useful external source, extracting its content, generating an AI-assisted summary, and verifying completion.

Example:

```text
What is reinforcement learning?
```

---

## `web_search`

Perform a semantic web search using a user-provided query.

Example:

```text
Search the web for the best hardcore bands in 2026
```

---

## `read_website_content`

Open a supplied URL and extract useful webpage content.

This capability was generated from workflow demonstrations.

Example:

```text
Open https://example.com and read the useful content
```

---

## `verify_project`

Inspect a local software repository, detect its technology stack, generate a safe verification plan, execute checks, and determine project health.

Example:

```text
Check if ~/Desktop/ghost is healthy
```

---

# Research Agent

The `research_topic` skill performs a real browser-backed research workflow.

```text
QUESTION
   ↓
WEB SEARCH
   ↓
RESULT DISCOVERY
   ↓
SELECT RELEVANT RESULT
   ↓
OPEN EXTERNAL SOURCE
   ↓
EXTRACT CONTENT
   ↓
AI ANALYSIS
   ↓
SUMMARY
   ↓
VERIFY
```

During final v0.3 testing, GHOST successfully researched:

```text
What is reinforcement learning?
```

It:

- opened DuckDuckGo
- found multiple search results
- selected an external source
- extracted source content
- generated an AI summary
- verified completion

---

# Software Project Verification

GHOST is not limited to browser workflows.

The `verify_project` capability uses a separate project executor.

For GHOST's own repository, the verifier can detect:

```text
Python
Node
Vite
```

It can safely generate checks such as:

```bash
python -m compileall -q .
npm run lint
npm run build
```

A final v0.3 verification produced:

```text
3 CHECKS
3 PASSED
0 FAILED
```

The project verifier can also inspect Git status so project health reflects the repository's real execution state.

This demonstrates GHOST's multi-executor architecture:

```text
REQUEST
   ↓
ROUTER
   ↓
SKILL
   ↓
EXECUTOR DISPATCHER
   ├── Browser Executor
   └── Project Executor
```

---

# Persistent Memory

GHOST stores task execution history in SQLite.

A task can contain:

```text
request
selected skill
provider
status
success
verification state
result
error
creation time
completion time
```

This allows GHOST to remember:

```text
what was attempted
what capability handled it
whether it succeeded
whether it was verified
what result was produced
when it happened
```

Successful executions are stored.

Failed executions are stored too.

Memory is also used to calculate skill experience and reliability.

---

# Failure Diagnosis

GHOST v0.3 does more than record that an execution failed.

It can classify likely failure causes.

Current categories include:

```text
bad_input
executor_failure
verification_failure
external_change
skill_design_issue
unknown
```

Example:

```json
{
  "failure_type": "verification_failure",
  "failure_reason": "The workflow executed, but GHOST could not verify that the expected outcome was successfully produced.",
  "should_revise_skill": false
}
```

A structural workflow problem can instead produce:

```json
{
  "failure_type": "skill_design_issue",
  "should_revise_skill": true
}
```

The current implementation is intentionally conservative.

Its purpose is to distinguish:

```text
THE SKILL IS BAD
```

from:

```text
THE INPUT WAS BAD
```

or:

```text
THE ENVIRONMENT CHANGED
```

This creates groundwork for future skill improvement without allowing GHOST to silently rewrite executable behavior.

---

# GHOST Control Center

GHOST includes a React + TypeScript web interface.

The control center exposes the internal agent process rather than hiding everything behind one chat response.

Users can:

- submit natural-language tasks
- inspect routing decisions
- view routing confidence
- inspect extracted variables
- provide missing information
- inspect execution results
- browse available skills
- inspect skill definitions
- review recent executions
- inspect project verification results

The visual design uses a dark GHOST-specific control-center interface built around an animated central agent presence.

---

# Architecture

```text
┌────────────────────────────────────┐
│                USER                │
│                                    │
│ Natural-language requests          │
│ Workflow demonstrations            │
└──────────────────┬─────────────────┘
                   ↓
┌────────────────────────────────────┐
│           AI REASONING             │
│                                    │
│ Intent understanding               │
│ Skill routing                      │
│ Variable extraction                │
│ Workflow generalization            │
└──────────────────┬─────────────────┘
                   ↓
┌────────────────────────────────────┐
│            SKILL LIBRARY           │
│                                    │
│ Reusable semantic capabilities     │
└──────────────────┬─────────────────┘
                   ↓
┌────────────────────────────────────┐
│         EXECUTOR DISPATCHER        │
└──────────────┬─────────────┬───────┘
               ↓             ↓
       Browser Engine   Project Engine
               ↓             ↓
               └──────┬──────┘
                      ↓
┌────────────────────────────────────┐
│            VERIFICATION            │
│                                    │
│ Did the intended task succeed?     │
└──────────────────┬─────────────────┘
                   ↓
┌────────────────────────────────────┐
│               MEMORY               │
│                                    │
│ Task history                       │
│ Skill experience                   │
│ Reliability classification         │
│ Failure diagnosis                  │
└────────────────────────────────────┘
```

GHOST combines:

```text
LLM reasoning
+
semantic skills
+
deterministic execution
+
verification
+
persistent memory
+
experience evaluation
```

---

# Technology

GHOST currently uses:

- **Python** — agent runtime, validation, execution, verification
- **FastAPI** — backend API
- **OpenAI models** — routing, reasoning, workflow generalization, research understanding
- **React** — control-center frontend
- **TypeScript** — frontend application logic and typing
- **Vite** — frontend tooling
- **Playwright** — browser execution
- **SQLite** — persistent task memory
- **Pydantic** — structured and validated agent data
- **JSON** — reusable semantic skill definitions

---

# Project Structure

```text
ghost/
├── ghost/
│   ├── ai/
│   │   ├── client.py
│   │   ├── router.py
│   │   └── providers/
│   │
│   ├── api/
│   │   ├── app.py
│   │   └── learning.py
│   │
│   ├── memory/
│   │   ├── database.py
│   │   └── failure.py
│   │
│   ├── models/
│   │
│   └── skills/
│       ├── executor.py
│       ├── learner.py
│       ├── project_verifier.py
│       ├── runner.py
│       └── storage.py
│
├── data/
│   └── skills/
│       ├── read_website_content.json
│       ├── research_topic.json
│       ├── verify_project.json
│       └── web_search.json
│
├── frontend/
│   └── src/
│
├── assets/
├── requirements.txt
└── README.md
```

---

# Run GHOST

## Clone

```bash
git clone https://github.com/ChristianBarajas/ghost-ai.git
cd ghost-ai
```

## Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

playwright install chromium
```

## OpenAI Configuration

Create:

```text
.env
```

with:

```text
OPENAI_API_KEY=your_key_here
```

Never commit API keys.

Load the environment:

```bash
set -a
source .env
set +a
```

## Start Backend

```bash
uvicorn ghost.api.app:app --reload --port 8000
```

## Start Frontend

In another terminal:

```bash
cd frontend

npm install
npm run dev
```

Open the Vite URL printed in the terminal.

---

# Example Requests

### Research

```text
What is reinforcement learning?
```

### Explicit Web Search

```text
Search the web for the best hardcore bands in 2026
```

### Read a Website

```text
Open https://example.com and read the useful content
```

### Verify a Software Project

```text
Check if ~/Desktop/ghost is healthy
```

### Missing Information

```text
Check if my project is healthy
```

GHOST can determine that `project_path` is missing and ask for it before continuing the same workflow.

---

# What GHOST Is Not

GHOST v0.3 is an experimental prototype.

It does not currently:

- continuously monitor everything on a computer
- understand every desktop application
- execute unrestricted operating-system actions
- learn every arbitrary browser interaction
- automatically trust AI-generated workflows
- autonomously perform consequential actions without approval
- proactively detect every repeated workflow
- perfectly recover from every website change
- learn arbitrary cross-application workflows
- train or contain a foundation model built from scratch

Workflow learning currently operates on structured demonstrations provided to GHOST.

The project should therefore be understood as an experiment in:

> **AI-assisted workflow learning, reusable agent capabilities, deterministic execution, verification, persistent experience, and adaptive personal software.**

---

# v0.3 Status

```text
UNDERSTAND      ✅ Natural-language intent reasoning

ROUTE           ✅ Dynamic skill selection

EXTRACT         ✅ Structured variable extraction

ASK             ✅ Missing-input detection

RESUME          ✅ Multi-turn continuation

LEARN           ✅ Demonstrations → skill candidate

VALIDATE        ✅ Learned skill validation

APPROVE         ✅ Approval before persistence

DISCOVER        ✅ Dynamic learned-skill discovery

ACT             ✅ Browser + project execution

VERIFY          ✅ Outcome verification

REMEMBER        ✅ Persistent execution history

EVALUATE        ✅ Experience-aware skill health

DIAGNOSE        ✅ Failure classification
```

---

# Future Direction

The long-term GHOST vision remains:

```text
OBSERVE
   ↓
UNDERSTAND
   ↓
LEARN
   ↓
RECOGNIZE
   ↓
SUGGEST
   ↓
APPROVE
   ↓
ACT
   ↓
VERIFY
   ↓
REMEMBER
   ↓
IMPROVE
```

Future exploration could include:

- proactive workflow recognition
- richer cross-application execution
- contextual skill suggestions
- skill versioning
- failure-aware skill repair proposals
- expanded desktop/tool integrations
- stronger long-term personalization

Consequential actions should remain permission-controlled.

---

# Why GHOST?

Most software expects users to learn how the software works.

GHOST explores the reverse:

> ### **Software that learns the user.**

Instead of every repetitive workflow remaining a manual chore—or requiring a developer to explicitly engineer another automation—GHOST explores whether repeated human behavior can gradually become reusable software capabilities.

That is the experiment.

---

<div align="center">

<img src="assets/ghost-logo.png" alt="GHOST Logo" width="320">

### GHOST

**Software that learns how you work.**

Built by Christian Barajas

</div>