# 📍 Domino SourceWatch: Team Status

> **Notice flow and guide:** The local document page now labels the original baseline and updated upload steps. Plan rows can be removed from an application and restored without deleting tracked requirements. A Guide page explains the workflow.


> **Public deployment live:** https://domino-sourcewatch.vercel.app (Vercel production). Landing page, /dashboard, /legacy.html, static assets, and clean local ZIP return 200 without authentication. Private-data API paths return 404. Public demo is fictional and browser-only; no real document or AI-key fields. Source/configuration update includes explicit static build overrides used for the successful deployment.


> **Public deployment preparation:** Static landing page, browser-only fictional demo, and downloadable local ZIP prepared for Vercel. Public build has no real upload or credential forms and no backend database. Simulation → shared review → reset test passes. Clean ZIP verified to contain local-mode UI without private records. Deployment is awaiting Vercel sign-in.


> **Download verification:** ZIP served through ports 8765 and 5173, extracted launcher --help ran successfully, and the archive excludes local databases, documents and AI settings. Saved/tested qwen2.5:7b with the live Ollama endpoint. Mock tests cover OpenAI-compatible request paths and model selection; no hosted-provider credential was configured. Upload tests verify local originals and versions.


> **Download and settings:** Landing page downloads a clean local-app ZIP. Settings saves an Ollama or OpenAI-compatible base URL, model, and optional local key, with a saved-connection test and remote-text acknowledgement. Uploaded originals are saved locally; linked notices still retain only URLs and reviewed evidence. Bundle excludes user data and keys. No public deployment was requested or created.


> **Launcher verification:** Setup passed with the installed qwen2.5:7b and English Tesseract data. Verified bundled UI routes, API routes, and assets on port 8765; Ctrl+C shut down the owned server and released the port; the Windows .cmd launcher restarted it successfully. Dashboard icons are bundled locally.


> **Local app launcher:** Start SourceWatch.cmd prepares dependencies and serves the built frontend plus backend on 127.0.0.1:8765. Setup checks Python/Node, the backend environment, frontend build, the local Ollama service/model, and Tesseract English data. Setup SourceWatch.cmd checks without starting the app. No model or system software is downloaded automatically. Ctrl+C stops the owned server; data persists in backend/domino.db.


> **Dashboard browser verification:** Recompared the fictional changed notice, observed one review item in each linked demo application, confirmed their shared requirement via the browser, and verified both Dashboard counts changed to zero with Continue preparing. Distinct deadlines remained 2035-07-20 and 2035-07-25; other applications were unaffected. Fictional shared requirement is now Confirmed for inspection.


> **Dashboard overview:** The Dashboard now lists each application, the count and expandable list of requirements needing review, its deadline/timezone, and a prioritized next action. Add/edit forms are collapsed by default. Counts deduplicate requirements and are derived from live requirement statuses.


> **Shared review verification:** Browser-tested Application Impact → review fictional shared transcript as Rejected → both demo applications update → Possible Plans shows the new status and alternative-confirmation action. Identity proof remains Confirmed with its original next step. Regression test covers Confirmed, Rejected, Unknown, and rejection of unreviewed confirmation. Review controls now require an explicit status choice and identify the shared scope. The fictional demo was left Rejected for inspection.


> **Impact and plan tables:** Application Impact and Possible Plans now show application, requirement status, and next action in compact tables. Source changes, review/edit controls, clarification drafts, and conditional options expand on demand.


> **Changed-notice verification:** Tested original upload → reviewed requirements → shared application link → updated upload → comparison history → requirement status and conditional plan. Live local API and browser verification show old/new text and both affected applications in the Source Changes table; unrelated evidence remains unchanged. Fictional records are labeled Changed notice demo and Shared requirement demo. Backend suite: 46 tests passed; frontend tests and build passed.


> **Source changes fix:** Comparisons now include their source identity. The Source Changes table is scoped to the selected notice and lists all tracked evidence, including requirements awaiting their first check. Check now and Refresh controls are available. Stable-source checks also process newly added evidence rather than skipping it.


> **Notice UI:** Requirement review now uses a compact table with editable descriptions, expandable source evidence, application selection, and explicit reviewed/save controls. The notice form uses a compact layout and shorter labels.


> **Embedded-image fix:** The linked-notice pipeline now OCRs large images embedded in webpages and includes their extracted content in change detection and evidence validation. Verified against the LICET recruitment page supplied by the user. The notice page now leads with the application and URL, labels the review step, hides optional search/upload tools, and prioritizes AI suggestions. OCR of complex tables still needs user verification.


> **Discovery and monitoring update:** Candidate sources can be searched using Bing and locally highlighted by Ollama; sources remain unverified until the user checks and confirms one. Linked sources are checked automatically every six hours while the backend runs, with the first check after one minute. Static HTML, images, and scanned PDFs are supported using local English Tesseract OCR; OCR and search can be inaccurate. Dynamic websites, sign-in pages, embedded webpage images, scheduled checks when the backend is stopped, and external notifications remain unsupported. Search results were unreliable in one live test and may be empty.


> **Local AI and links:** Ollama suggests requirements with source sentences and context for explicit user review. Public HTTPS PDF links can be checked again; linked notices retain the URL, hash, and reviewed evidence, not the full document text. Search opens a web search for the user to verify the official notice; selection and checks are manual. The separate upload workflow still stores extracted text. Local AI was smoke-tested with qwen2.5:7b on fictional text. OCR, scheduled monitoring, and other AI providers remain unfinished.


> **Requirement extraction update:** Text-based PDFs can be scanned locally for candidate sentences, with page and paragraph context. Users edit and explicitly review each selection before it enters a plan; saved evidence is tracked in later comparisons. The keyword-based suggestions are incomplete and are not AI; all extracted sentences remain available for manual review. Scanned PDFs still require OCR.


> **Latest update:** Applications, requirement descriptions, and per-application timing assumptions can now be corrected in the workspace; editing a requirement reopens review. Shared requirement reviews select the correct control. Fictional demo PDFs and walkthrough are included. Backend suite: 33 passing tests; frontend suite: 4 passing tests. Automated monitoring, notifications, sending messages, authentication, and working-day/timezone-aware estimates remain unfinished.


> **Previous integration update:** The full backend suite passes (32 tests), including updated planning tests and a shared-requirement/repeated-comparison test. The frontend can link a requirement to multiple applications, compare later versions of a tracked source, and reopen saved comparisons. Dashboard controls for unavailable search and notifications were removed. Automated monitoring, notifications, messaging, and persistent user accounts are not implemented. Plans remain generic, conditional guidance; timing uses calendar days and does not account for time zones or working days.


> **Integration update, 2026-12-25:** Applications, evidence-linked requirements, comparisons, reviews, conditional plans, timing and saved comparison history are connected through the API. A fictional-PDF integration test passes. Plans are generic guidance, not an automated eligibility decision. Automatic monitoring, notifications, and sending messages are not implemented. The planning tests have since been aligned with the current API (see latest update above).


> **Earlier integration update, 2026-12-24:** The frontend now sends PDF uploads, an exact evidence sentence, and comparison requests to the document API through the Vite proxy. Results display the real evidence status and text. The other dashboard screens still use fictional data and are labeled accordingly. Planning services exist, but their API routes and the document-to-planner handoff are missing; earlier planning-complete entries below do not establish integration. Full end-to-end planning remains incomplete.


> **Goal:** Show how a change in a notice's supporting evidence affects an application plan, while unknown information stays clearly marked as unknown.

| | |
|---|---|
| **Last updated** | `2026-12-23 19:35` by `Person 1` |
| **Today is** | Hackathon day not reported |
| **Overall health** | 🟦 Core workflow connected and tested; monitoring and accounts remain |
| **Next milestone** | Run the fictional demo and validate the workflow with users |

**Status key:** ⬜ Not started · 🟦 In progress · ✅ Done · 🟥 Blocked · ⏸️ Deferred

**How to use this file:** Update it at every sync and whenever a task changes status. Keep entries short and link to issues or PRs. This repo is public, so never put API keys, personal data, or private documents here.

---

## 1. Pipeline at a Glance

```text
Person 1                    Person 2                    Person 3

Reads both notices    →    Updates the plan      →    Shows the result
and finds changes          and next steps              on the website
```

| Stage | Owner | Health | Handoff status |
|---|---|---|---|
| 📄 Document and change detection | Person 1 | ✅ | API implemented; cross-team handoff not yet tested |
| 🧠 Planning and agent logic | Person 2 | 🟦 | Planning services exist; API and handoff not connected |
| 🖥️ Frontend and demo | Person 3 | 🟦 | PDF comparison connected; remaining screens use fictional demo data |
| 🔗 End-to-end integration | All | ⬜ | |

---

## 2. Day 1 Gate: Shared Data Format

**Everyone is blocked on this. Agree it together on Day 1** so the document engine, planner, and frontend connect without rework.

- [ ] Fields for `Application`, `SourceDocument`, `EvidenceSpan`, `Requirement`, `ChangeEvent`, `PlanOption`
- [ ] Requirement status values: `confirmed`, `rejected`, `unknown`, `needs_review`, `unavailable`
- [ ] **P1 → P2 handoff:** shape of a change event (which evidence changed, old text, new text, which requirement)
- [ ] **P2 → P3 handoff:** shape of affected applications, plans, and timing estimate
- [ ] **P3 → P1 handoff:** how two PDF versions are uploaded
- [ ] API endpoints with example JSON for each
- [ ] Error format for unreadable or missing files
- [ ] Location of shared fictional demo data (`demo/`)

**Agreed on:** `YYYY-MM-DD` · **Contract doc:** _link_

---

## 3. Person 1: Document and Change Detection

**Owner:** Person 1 · **Status:** ✅ Backend implemented; integration pending · **Main job:** Find what changed in a notice.
**Tools:** Python, FastAPI, PyMuPDF

| # | Task | Status | Link |
|---|---|---|---|
| 1.1 | Build the PDF upload feature | ✅ | `POST /sources` |
| 1.2 | Extract text from original and updated notices | ✅ | Text, paragraphs, and page numbers |
| 1.3 | Identify the supporting sentence and surrounding paragraph for a requirement | ✅ | Exact sentence saved with paragraph and page |
| 1.4 | Compare the two versions | ✅ | `POST /sources/{id}/compare`; whole-document matching |
| 1.5 | Mark changed or missing evidence as **Needs review** | ✅ | Unreadable PDF returns **Unavailable** |
| 1.6 | Create sample (fictional) notices | ✅ | Fictional PDFs generated in pytest tests; no standalone demo files |

**Target output:**
> "The sentence about accepting semester marksheets has changed."

**Done when:** Given two PDFs, the backend returns the changed evidence with old text, new text, and a **Needs review** state. Unreadable files return **Unavailable**, never "unchanged". **P1 implementation and focused tests are complete; integration with P2/P3 has not been verified.**

**Blockers:** _None_

---

## 4. Person 2: Planning and Agent Logic

**Owner:** `@name` · **Status:** ✅ · **Main job:** Decide how the change affects the user's plan.
**Tools:** Python, SQLite, an LLM API or local model

| # | Task | Status | Link |
|---|---|---|---|
| 2.1 | Store applications, requirements, deadlines, and document status | ✅ | |
| 2.2 | Identify which applications depend on the changed requirement | ✅ | |
| 2.3 | Create possible plans for **accepted / rejected / unknown** cases | ✅ | |
| 2.4 | Estimate the latest useful time to receive clarification | ✅ | |
| 2.5 | Generate a clarification question for the user to review | ✅ | |

**Target output:**
> "Internship A needs review. Ask whether semester marksheets are accepted."

**Done when:** A change event produces the list of affected applications, plans for all three cases, a timing estimate (or an *uncertain* status if inputs are missing), and a draft question. The question is never sent without user approval.

**Blockers:** _None_

---

## 5. Person 3: Frontend and Demo

**Owner:** `@name` · **Status:** ⬜ · **Main job:** Build the website users and judges see.
**Tools:** React, Tailwind CSS

| # | Task | Status | Link |
|---|---|---|---|
| 3.1 | Notice-upload page | ⬜ | |
| 3.2 | Original and updated text side by side | ⬜ | |
| 3.3 | Affected applications and their statuses | ⬜ | |
| 3.4 | Possible plans and timing estimate | ⬜ | |
| 3.5 | Fictional demo scenario | ⬜ | |
| 3.6 | Presentation and screenshots | ⬜ | |

**Target screen:**
> 🔴 Source changed → ⚠️ Requirement needs review → 📋 View next steps

**Done when:** A user can upload two versions and see the change, affected applications, next steps, and timing without touching the backend manually.

**Blockers:** _None_

---

## 6. 5-Day Plan

Mark each cell when finished. 🎯 marks the day's goal.

| Day | Person 1 | Person 2 | Person 3 | Status |
|---|---|---|---|---|
| **1** | ✅ Fictional test PDFs and PDF extraction | Design application and requirement data | Design website screens | ⬜ |
| **2** | ✅ Compare original and updated text | Connect requirements to applications | Build upload and dashboard pages | ⬜ |
| **3** | ✅ Mark changed evidence for review | Build possible plans and timing estimate | Connect frontend to backend | ⬜ |
| **4** | ✅ Test missing, unchanged, and formatting changes | Test accepted, rejected, unknown cases | Display source changes and plans | ⬜ |
| **5** | Fix document issues | Fix planning issues | Prepare demo and presentation | ⬜ |

**Day goals**

- 🎯 **Day 1:** Data format agreed, sample notices exist, PDF text extracts, screens designed.
- 🎯 **Day 2:** Two notice versions compare; requirements link to applications; upload and dashboard pages exist.
- 🎯 **Day 3:** Full flow works end to end, even if rough.
- 🎯 **Day 4:** Edge cases tested and the website shows real results.
- 🎯 **Day 5:** Bug fixes only, then demo and presentation. **No new features.**

---

## 7. Integration Checkpoints

The key handoffs. Tick them only when tested between the two people, not when one side is "ready".

| Handoff | From → To | Status | Tested on |
|---|---|---|---|
| Upload two PDF versions | P3 → P1 | ⬜ | Endpoint exists; P3 handoff not tested |
| Change event (changed evidence, old and new text) | P1 → P2 | ⬜ | API response exists; P2 handoff not tested |
| Affected applications, plans, timing, draft question | P2 → P3 | ⬜ | |
| Full flow: upload → change → plan → display | All | ⬜ | |

**Example workflow to verify**

| Step | Person | Expected output | Works |
|---:|---|---|---|
| 1 | P3 | User uploads two notice versions | ⬜ |
| 2 | P1 | Backend identifies the changed sentence | ⬜ |
| 3 | P2 | Planning logic finds affected applications | ⬜ |
| 4 | P2 | Creates possible next steps and timing estimate | ⬜ |
| 5 | P3 | Website shows the change and revised plan | ⬜ |

---

## 8. Final Demo Readiness

| # | Demo step | Works | Notes |
|---:|---|---|---|
| 1 | Upload the **original notice** | ⬜ | |
| 2 | Show the user's initial plan | ⬜ | |
| 3 | Upload the **updated notice** | ⬜ | |
| 4 | Highlight the changed requirement | ⬜ | |
| 5 | Show affected application and possible next steps | ⬜ | |
| 6 | Add a fictional official clarification and show the updated plan | ⬜ | |

- [ ] Runs from a clean checkout
- [ ] Backup recording or screenshots ready
- [ ] Presentation drafted
- [ ] Everyone has rehearsed their part
- [ ] Demo uses fictional data only

---

## 9. Test Scenarios

| Scenario | Owner | Test written | Passing |
|---|---|---|---|
| Supporting sentence removed | P1 | ✅ | ✅ |
| Sentence stays, surrounding condition changes | P1 | ✅ | ✅ |
| Only whitespace or formatting changes (should not alarm) | P1 | ✅ | ✅ |
| Updated file unreadable (shows **Unavailable**) | P1 | ✅ | ✅ |
| Sentence edited, including adding “not” | P1 | ✅ | ✅ |
| Sentence moved to another page | P1 | ✅ | ✅ |
| Corrupt, encrypted, or text-free PDF | P1 | ✅ | ✅ |
| Deadline changes | P2 | ⬜ | ⬜ |
| Accepted, rejected, and unknown cases each give a plan | P2 | ⬜ | ⬜ |
| Unclear requirement stays **Unknown** | P2 | ⬜ | ⬜ |
| Two sources conflict | P2 | ⬜ | ⬜ |
| Document added after an earlier uncertainty | All | ⬜ | ⬜ |

> P1's fictional-PDF test suite passes. No planning or end-to-end evaluation results are claimed.

---

## 10. Blockers and Risks

### Blockers (need action now)

| # | Blocker | Blocks | Who can fix | Raised |
|---|---|---|---|---|
| | _None yet_ | | | |

### Known risks

| Risk | Mitigation |
|---|---|
| Parts don't connect at the end | Agree the data format on Day 1; test handoffs from Day 3 |
| PDF extraction fails on complex layouts | Use simple text-based PDFs for the demo |
| Frontend and planner integration is unverified | P1 endpoints are available; agree the shared contract and test both handoffs |
| Scope grows | Must-haves first; no new features on Day 5 |
| LLM suggests unsupported rules | Deterministic logic first; user confirms everything |

---

## 11. Decisions and Open Questions

| Date | Decision | Decided by |
|---|---|---|
| | Example: Use SQLite for the MVP | All |

| Open question | Owner | Needed by |
|---|---|---|
| Which LLM (API or local)? | P2 | Day 2 |
| Which license? | All | Before final submission |
| Demo format and time limit? | P3 | Day 3 |

---

## 12. Daily Update Log

_Newest first. Each person adds 1 to 3 lines at end of day: done, doing next, blocked on._

### Hackathon day not reported · `2026-12-23`

- **P1:** Done: PDF extraction/upload, evidence saving, comparison, and focused tests (21 passing). Next: agree the shared API contract and test integration. Blocked: none reported.
- **P2:** Progress not reported.
- **P3:** Progress not reported.

---

## 13. Working Agreements

| | |
|---|---|
| **Sync** | _day and time_ · _channel link_ |
| **Reviews** | One other person reviews before merging to `main` |
| **Branches** | `p1/feature`, `p2/feature`, `p3/feature` |
| **Definition of done** | Works end to end on demo data, merged to `main`, this file updated |

**Links:** [README](./README.md) · Issues: _link_ · Pull requests: _link_ · Slides: _link_

---

_Fictional or synthetic data only. Never commit API keys or private documents._