# 🧩 Domino SourceWatch

### When the notice changes, your plan should know.

Domino SourceWatch is an AI-assisted application planning system that tracks the **evidence behind application requirements**. When a notice changes, it shows which requirements and application plans may be affected, helps you review the change, compares possible next steps, and tells you when a clarification would still be useful.

![Status](https://img.shields.io/badge/status-local%20hackathon%20prototype-blue)
![Track](https://img.shields.io/badge/track-AI%20%26%20Agentic%20Systems-blue)
![Hardware](https://img.shields.io/badge/hardware-none%20required-lightgrey)
![License](https://img.shields.io/badge/license-not%20selected-lightgrey)

> **Project status:** A working local hackathon prototype. Launch the frontend and backend together with **Start SourceWatch.cmd**. Local Ollama extraction, OCR, reviewed requirements, evidence comparison, impact tables, planning, and background link checks are implemented. Some design sections below describe broader goals; see [STATUS.md](STATUS.md) for verified progress and limitations.

---

## Table of Contents

- [The Problem](#the-problem)
- [Our Solution](#our-solution)
- [Example Scenario](#example-scenario)
- [Core Idea](#core-idea)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [System Architecture](#system-architecture)
- [Agentic Workflow](#agentic-workflow)
- [Technology Stack](#technology-stack)
- [Data Model](#data-model)
- [Project Structure](#project-structure)
- [Planned API Endpoints](#planned-api-endpoints)
- [MVP Scope](#mvp-scope)
- [Hackathon Demo](#hackathon-demo)
- [Testing and Evaluation](#testing-and-evaluation)
- [Responsible Design](#responsible-design)
- [Limitations](#limitations)
- [Existing Work and Differentiation](#existing-work-and-differentiation)
- [Roadmap](#roadmap)
- [Team](#team)
- [Getting Started](#getting-started)
- [Contributing](#contributing)
- [License](#license)

---

## The Problem

Students and applicants juggle many opportunities at once: internships, scholarships, university programs, jobs and government schemes. Each one has its own eligibility conditions, required documents, accepted alternatives, deadlines and submission rules.

The hard part starts when **a notice changes after you have already made a plan.**

> **Example.** The original notice says: *"Individual semester marksheets are accepted."*
> A student plans to apply with individual marksheets. Later the notice is updated and that sentence disappears. The student never notices and keeps following a plan the current notice no longer supports.

A basic change-monitoring tool says:

> "This document changed."

Domino SourceWatch tries to answer the more useful question:

> **"Which requirement and application plan may be affected, and what should I review next?"**

---

## Our Solution

Domino SourceWatch links five things together:

| # | Layer | Meaning |
|---|---|---|
| 1 | **Source document** | The notice that contains the rule |
| 2 | **Evidence** | The exact supporting text plus its surrounding context |
| 3 | **Requirement** | The interpreted application condition |
| 4 | **Application** | The opportunity affected by that condition |
| 5 | **Plan** | The user's possible next steps and deadlines |

When the supporting text or its context changes, the requirement is marked **Needs review** and every connected application and plan is flagged. **The user stays in control** of all confirmations and external actions.

---

## Example Scenario

A student applies to two fictional opportunities and has individual semester marksheets, but no consolidated marksheet yet.

| Application | Deadline | Document requirement |
|---|---|---|
| Internship A | 20 July | Marksheet required |
| Scholarship B | 25 July | Marksheet required |

**Original notice:** "Individual semester marksheets are accepted." The user reviews and confirms the extracted requirement.

**Updated notice:** the supporting sentence is removed or its context changes.

**Domino SourceWatch reports:**

```text
Source change detected

Requirement:
  Acceptance of individual semester marksheets

Current status:
  Needs review

Affected applications:
  - Internship A
  - Scholarship B

Reason:
  The current source no longer confirms the previously recorded rule.
```

**Possible next steps:**

| Situation | Suggested next step |
|---|---|
| Individual marksheets are confirmed as accepted | Continue preparing them |
| Consolidated marksheet is explicitly required | Prepare the consolidated marksheet |
| The current notice is unclear | Ask the organization for clarification |
| The source cannot be accessed | Upload a current copy or review it manually |

> ⚠️ A missing sentence does **not** prove an alternative is rejected. The requirement stays **Unknown** until supported by current evidence or a user-reviewed clarification.

---

## Core Idea

### From a source change to a decision change

```text
Evidence changes
      ↓
A requirement needs review
      ↓
Affected applications are identified
      ↓
Possible plans are compared
      ↓
A useful clarification time is estimated
```

The goal is to show the **consequences** of a change, not just a document diff.

### Latest useful clarification

For an unresolved requirement, the system estimates:

> *"By when would receiving an answer still change my available next steps?"*

The estimate depends on:

- Application deadline and time zone
- Document preparation time
- Time needed to complete the application
- User availability
- Working-day assumptions
- Known dependencies

If inputs are incomplete, the system shows a **range** or an **uncertain** status rather than a false precise answer.

> The latest useful time to **receive an answer** is not the same as the latest useful time to **send a question**. Sending time also depends on the organization's response time, which is often unknown.

---

## Key Features

1. **Application tracking:** name, organization, deadline, required and available documents, status, source notice.
2. **Source-linked requirements:** every reviewed requirement keeps its source document, exact quote, surrounding paragraph, page/section location, document version and review status.
3. **Notice comparison:** detects removed or edited supporting text, changed surrounding context, new conditions in tracked sections, and unreadable sources.
4. **Requirement review states:** see the table below.
5. **Impact mapping:** finds the applications and plans connected to an affected requirement.
6. **Possible plans:** shows next steps without presenting an unconfirmed rule as fact.
7. **Human review and approval:** users confirm or correct requirements, choose recovery actions, edit clarification drafts, and approve any message before it is sent.

### Requirement states

| Status | Meaning |
|---|---|
| ✅ **Confirmed** | Current, reviewed evidence supports the requirement |
| ❌ **Rejected** | Current, reviewed evidence explicitly rejects a condition |
| ❓ **Unknown** | Available evidence does not answer the question |
| 🔍 **Needs review** | Supporting text or relevant context changed |
| 🚫 **Unavailable** | The source could not be accessed or processed |

---

## How It Works

1. **Add an application:** name, deadline, document status, relevant notice.
2. **Extract candidate requirements:** the system proposes requirements; an AI model may help, but the user reviews them before they count as confirmed.
3. **Connect requirements to evidence:** quote, context, source version and location are stored.
4. **Compare an updated notice:** for the MVP, the user uploads a second version.
5. **Mark affected requirements:** changed, missing or unavailable evidence sets the requirement to review.
6. **Recalculate possible plans:** affected applications and actions are shown under confirmed and unknown conditions.
7. **User reviews the result:** check the source, correct extraction errors, choose what to do.

---

## System Architecture

```mermaid
flowchart TD
    A["User uploads notice"] --> B["Document processor"]
    B --> C["Candidate requirements"]
    C --> D["User review"]
    D --> E["Evidence and application store"]
    F["Updated notice"] --> G["Change comparator"]
    E --> G
    G --> H["Affected requirements"]
    H --> I["Planning engine"]
    I --> J["Reviewable plans and timing"]
```

| Component | Responsibility |
|---|---|
| **Frontend** | Upload notices; display evidence, changes and plans |
| **Backend API** | Manage applications, documents, requirements and events |
| **Document processor** | Extract text from supported files |
| **Evidence tracker** | Connect requirements to source text and versions |
| **Change comparator** | Detect changes in tracked text and context |
| **Planning engine** | Identify affected plans and compute possible next steps |
| **AI assistant** | Suggest candidate requirements and clarification questions |
| **Database** | Store application, source, evidence and planning data |

---

## Agentic Workflow

The system performs a **reviewable** sequence of actions:

1. **Observe** a document update
2. **Check** supporting evidence and surrounding context
3. **Identify** affected requirements and applications
4. **Plan** possible next steps
5. **Prepare** a clarification question if information is missing
6. **Update** the plan after a user-reviewed answer is added

**Design rule:** use deterministic application logic wherever possible. The LLM may assist with finding candidate requirements, explaining a detected change, and drafting a clarification question.

An LLM response alone is **never** treated as proof that a document is accepted, a user is eligible, a deadline is correct, a message was sent, or an application was submitted.

---

## Technology Stack

*Suggested stack for the prototype:*

| Layer | Technology |
|---|---|
| Frontend | React or Next.js |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite (MVP) |
| PDF processing | PyMuPDF |
| Planning logic | Python |
| AI | An LLM API or a local model |
| Version control | Git and GitHub |
| Packaging (optional) | Docker |

> One model is enough for the MVP. Separate models per responsibility are not required.

---

## Data Model

<details>
<summary><b>Application</b></summary>

| Field | Purpose |
|---|---|
| `id` | Unique application identifier |
| `name` | Opportunity name |
| `organization` | Organization offering the opportunity |
| `deadline` | Submission deadline |
| `timezone` | Deadline time zone |
| `status` | Application progress |
</details>

<details>
<summary><b>SourceDocument</b></summary>

| Field | Purpose |
|---|---|
| `id` | Unique source identifier |
| `application_id` | Related application |
| `name` | Notice name |
| `source_url` | Optional source URL |
| `version` | Stored version |
| `content_hash` | Detects file changes |
| `last_checked` | Last comparison time |
| `status` | Current, changed, unavailable or processing error |
</details>

<details>
<summary><b>EvidenceSpan</b></summary>

| Field | Purpose |
|---|---|
| `id` | Unique evidence identifier |
| `source_id` | Related document |
| `quote` | Supporting text |
| `context` | Surrounding paragraph or section |
| `location` | Page, section or text position |
| `state` | Current, needs review or unavailable |
</details>

<details>
<summary><b>Requirement</b></summary>

| Field | Purpose |
|---|---|
| `id` | Unique requirement identifier |
| `application_id` | Related application |
| `description` | Requirement description |
| `evidence_id` | Supporting evidence |
| `status` | Confirmed, rejected, unknown or needs review |
| `reviewed_by_user` | Indicates user confirmation |
</details>

<details>
<summary><b>ChangeEvent</b></summary>

| Field | Purpose |
|---|---|
| `id` | Unique change identifier |
| `evidence_id` | Affected evidence |
| `old_text` | Previous supporting text |
| `new_text` | Updated text, if identifiable |
| `detected_at` | Time of comparison |
| `affected_applications` | Applications requiring review |
</details>

<details>
<summary><b>PlanOption</b></summary>

| Field | Purpose |
|---|---|
| `id` | Unique plan identifier |
| `application_id` | Related application |
| `condition` | Assumption or confirmed condition |
| `next_action` | Proposed user action |
| `estimated_duration` | User-entered or reviewed estimate |
| `latest_useful_answer` | Estimated clarification time, if available |
| `status` | Possible, blocked, uncertain or completed |
</details>

---

## Project Structure

*Proposed structure; may change during implementation.*

```text
domino-sourcewatch/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── styles/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   │   ├── document_processor.py
│   │   │   ├── evidence_tracker.py
│   │   │   ├── change_comparator.py
│   │   │   └── planning_engine.py
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── demo/
│   ├── notices/
│   └── sample_scenarios/
├── docs/
│   └── architecture.md
├── .gitignore
└── README.md
```

---

## Planned API Endpoints

*Proposals only; not yet implemented.*

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/applications` | Create an application |
| `GET` | `/applications` | List applications |
| `POST` | `/sources` | Upload a source document |
| `POST` | `/sources/{id}/compare` | Compare an updated version |
| `GET` | `/changes/{id}` | View a detected change |
| `GET` | `/applications/{id}/requirements` | View requirements |
| `PATCH` | `/requirements/{id}` | Review or correct a requirement |
| `GET` | `/applications/{id}/plans` | View possible next steps |

---

## MVP Scope

### Must-have

- [ ] Create two fictional applications
- [ ] Upload original and updated text-based notices
- [ ] Extract text from a simple PDF
- [ ] Record one reviewed requirement and its supporting paragraph
- [ ] Compare original and updated evidence
- [ ] Mark changed evidence as **Needs review**
- [ ] Show affected applications
- [ ] Display two or more possible next steps
- [ ] Estimate a useful clarification time from entered assumptions
- [ ] Let the user review and correct the requirement

### Optional

- [ ] AI-assisted requirement extraction
- [ ] Draft clarification questions
- [ ] Automatic monitoring of public sources
- [ ] Additional application scenarios
- [ ] Scanned-PDF support

---

## Hackathon Demo

**Setup:** fictional notices and a fictional student profile.

1. Add two applications.
2. Upload an original notice.
3. Show the source sentence supporting a requirement.
4. Let the user confirm the requirement.
5. Upload an updated notice.
6. Show the changed or missing evidence.
7. Mark the requirement as **Needs review**.
8. Display the affected applications.
9. Show possible next steps and the timing estimate.
10. Add a fictional official clarification and watch the plan update.

**Expected result:** the audience sees how a change in supporting evidence affects an application plan, while unknown information stays clearly marked.

---

## Testing and Evaluation

Tests use fictional notices with known changes.

**Scenarios**

- A supporting sentence is removed
- A sentence remains but its surrounding condition changes
- Only whitespace or formatting changes
- A deadline changes
- The updated file cannot be read
- Two sources appear to conflict
- A requirement is unclear
- A document is added after a previous uncertainty

**Baselines**

1. **Static checklist:** no source-change checks
2. **Basic change alert:** only says the document changed
3. **Domino SourceWatch:** shows affected requirements and possible plan changes

**Planned metrics**

- Relevant changes detected / missed
- Harmless changes incorrectly flagged
- Affected applications correctly identified
- Unsupported alternatives suggested
- Unknown rules incorrectly marked as confirmed
- Plans that remain feasible in simulated scenarios
- Time required to review a change

> These are planned measurements. Results will be added after testing.

---

## Responsible Design

- A removed sentence does not automatically mean a rule is rejected.
- A matching quote does not guarantee its surrounding meaning is unchanged.
- An unavailable source is marked **unavailable**, never "unchanged".
- Missing or unclear information is shown as **unknown**.
- Official organizations make the final application and eligibility decisions.
- Users should always review the current official notice.
- Users approve any message before it is sent.
- Personal documents are handled with user consent and suitable access controls.
- Fictional or synthetic data is used for the hackathon demo.

---

## Limitations

- Complex or scanned PDFs may not be extracted correctly.
- Relevant changes outside the tracked section may be missed.
- A quote can stay unchanged while its meaning changes elsewhere.
- User-entered preparation times may be inaccurate.
- An organization may not respond to a clarification request.
- Multiple official sources can conflict.
- The prototype cannot guarantee eligibility or application success.
- A simulated plan does not guarantee a real-world outcome.

---

## Existing Work and Differentiation

Document monitoring, source tracking, application planning and change-impact analysis are all established areas. Domino SourceWatch explores one specific combination:

> **Changed application evidence → uncertain requirement → affected applications → possible plans → useful clarification timing.**

This project does **not** claim to be the first system to implement this combination. A deeper review of existing products, research and patents is needed before making any novelty claim.

---

## Roadmap

- [ ] Monitor public notices on a schedule
- [ ] Support more applications and document types
- [ ] Detect relevant changes across larger sections
- [ ] OCR support for scanned documents
- [ ] Better question prioritization
- [ ] Deadline estimates shown as ranges
- [ ] User-selected notifications
- [ ] Multi-language support
- [ ] Secure accounts and access controls
- [ ] Extend to grants and other document-based workflows

---

## Team

| Member | Focus | Responsibilities |
|---|---|---|
| **Member 1** | Documents and Evidence | PDF text extraction, quote and context storage, notice comparison, change event generation |
| **Member 2** | Planning and Agent Logic | Application and requirement data, dependency mapping, possible plans, clarification timing, AI-assisted explanations and drafts |
| **Member 3** | Frontend and Demo | Upload and review screens, side-by-side comparison, application and plan views, demo scenarios and presentation |

**Shared:** agree on data formats and API contracts, test integration, review false or unsupported suggestions, prepare the final demo.

---

## Getting Started

SourceWatch is a local, single-user hackathon prototype. Each installation has its own SQLite database and uses Ollama on that computer. The launcher serves the frontend and backend together at **http://127.0.0.1:8765**.

### Windows: one launcher

1. Install Python 3.11+ and Node.js 20+ (Node.js LTS recommended). Include Python and Node on PATH.
2. Install and start Ollama. Install a local model, for example `ollama pull qwen2.5:7b` (approximately 4.7 GB). Any first installed model is currently used by the app, so use a local text/instruction model.
3. For image/scanned-notice OCR, install Tesseract OCR with English language data. The standard Windows path `C:\Program Files\Tesseract-OCR` is detected automatically; otherwise add it to PATH.
4. Double-click **Start SourceWatch.cmd**. First run creates `backend/.venv`, installs missing project dependencies, builds the frontend, checks Ollama/model/OCR, and opens the app. Later runs reuse the setup and rebuild when source files change.

Keep the launcher window open. Press **Ctrl+C** in it to stop the server. Closing the browser tab does not stop the app. Setup downloads require internet; finding and checking public notices also require internet. Local AI and OCR run on this computer.

**Setup SourceWatch.cmd** performs the same setup and checks without launching the server. Missing components print the next step. The app can still open so you can configure AI in Settings; setup check mode reports missing components as failures. The launcher does not automatically download a model or install system software.

### Command line / macOS / Linux

```sh
python local_app.py --setup
python local_app.py --check
python local_app.py --no-browser --port 8766
```

On macOS/Linux use `python3` if needed. Install Tesseract with English data and make `tesseract` available on PATH. The Windows launcher is the tested path; macOS/Linux wrappers have not been tested.

### Local data and monitoring

Data lives at `backend/domino.db`. For a backup, stop SourceWatch and copy that file. Restoring the file restores that installation's applications and reviewed evidence. No account or cross-device sync is provided. Linked notices retain the URL, hash, and reviewed evidence; uploaded notices retain extracted text and original files in backend/documents/. The data is not automatically encrypted.

Automatic checks run about one minute after startup and every six hours while the backend is running. Keep the launcher open for monitoring. The UI shows check status and allows manual checks.

### Reproduce the demo

Use the fictional files in `backend/demo/notices/`, or see `frontend/README.md` for the walkthrough. While the local app is running, create the scripted changed-notice demo with `backend\.venv\Scripts\python.exe backend/demo/check_changed_notice.py`. It creates labeled fictional applications and comparisons in the local database. Use `--url http://127.0.0.1:5173` to target the Vite development server instead.

### Developer checks

```powershell
python -m unittest discover -s tests
cd backend
.\.venv\Scripts\python.exe -m pytest
cd ../frontend
npm test
npm run build
```

The existing Vite development workflow is still available on port 5173, with the API on port 8000. The local launcher uses the built frontend on port 8765 and does not require Vite to stay running.

---

## Contributing

Contributions and feedback are welcome once the prototype is underway. Please open an issue to discuss larger changes first. Any test data you add must be fictional or synthetic.

---

## License

A license has not yet been selected. Add a `LICENSE` file once the team decides how the project may be used (for example MIT or Apache-2.0).

---

<p align="center"><b>When the notice changes, your plan should know.</b></p>
## Download and AI configuration

The landing page offers **Download local app**: a ZIP containing the launcher, source, built frontend, dependencies manifests, and fictional demo files. Extract it to a folder on your desktop and run **Start SourceWatch.cmd**. Python 3.11+ and Node.js 20+ are prerequisites; Tesseract is needed for OCR. Model weights and system software are not bundled.

In **Settings**, select **Ollama** or **OpenAI-compatible**, enter the API base URL and model name, optionally supply an API key, save, and test the connection. Ollama example: `http://127.0.0.1:11434`, model `qwen2.5:7b`. OpenAI-compatible endpoints should include their API base path, such as `https://your-server.example/v1`; endpoints must support JSON chat completions and the model-list test uses `/models`. Other API formats are not supported. Remote endpoints require an explicit acknowledgement that notice text will leave the computer.

Settings and optional credentials are stored locally in `backend/local-settings.json` without encryption. They are ignored by Git and excluded from the download, together with databases, saved uploads, virtual environments, and node_modules.

Build/update the downloadable ZIP with `python package_local.py` after `npm --prefix frontend run build`, or launch using **Start SourceWatch.cmd**, which refreshes the ZIP. The `/api/download` route serves it. Hosting the landing page requires this backend route (or a separately hosted ZIP); the public deployment uses the separate static build described below.

## Public landing page and demo

The public build serves only static files: the landing page, a fictional interactive demo, and a clean downloadable ZIP. It deploys no Python API, shared database, upload handler, or AI credential storage. Demo review changes exist only in that visitor's browser memory and reset on reload. Real notice processing and user configuration are available in the downloaded local app.

Build with `npm --prefix frontend ci` followed by `python build_public.py`. This first builds local mode and packages it, then separately builds public-demo mode to `public-site/` and copies the clean ZIP to `public-site/downloads/sourcewatch-local.zip`. The public archive excludes databases, uploaded files, AI settings, and keys.

Vercel: sign in using `vercel login`, then deploy the prepared static directory with `vercel deploy --cwd public-site --prod --yes`. The root `vercel.json` also supports building from this repository. Only `public-site/` is published. The `/dashboard` rewrite loads the demo workspace.

Public website: https://domino-sourcewatch.vercel.app

Public demo: https://domino-sourcewatch.vercel.app/dashboard

Local app ZIP: https://domino-sourcewatch.vercel.app/downloads/sourcewatch-local.zip

The production alias was verified without authentication. Private-data API routes return 404 on this static deployment. The local app still supports user-selected AI endpoints; choosing a remote provider in local Settings sends notice text to that provider only after the explicit acknowledgement.
