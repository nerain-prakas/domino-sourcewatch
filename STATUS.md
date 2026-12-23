# 📍 Domino SourceWatch: Team Status

> **Goal:** Show how a change in a notice's supporting evidence affects an application plan, while unknown information stays clearly marked as unknown.

| | |
|---|---|
| **Last updated** | `YYYY-MM-DD HH:MM` by `@name` |
| **Today is** | Day `_` of 5 |
| **Overall health** | 🟡 Planning (nothing built yet) |
| **Next milestone** | Day 1: agree the data format together |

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
| 📄 Document and change detection | Person 1 | ⬜ | Not yet sending changes to Person 2 |
| 🧠 Planning and agent logic | Person 2 | ⬜ | Not yet sending plans to Person 3 |
| 🖥️ Frontend and demo | Person 3 | ⬜ | Not yet connected to backend |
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

**Owner:** `@name` · **Status:** ⬜ · **Main job:** Find what changed in a notice.
**Tools:** Python, FastAPI, PyMuPDF

| # | Task | Status | Link |
|---|---|---|---|
| 1.1 | Build the PDF upload feature | ⬜ | |
| 1.2 | Extract text from original and updated notices | ⬜ | |
| 1.3 | Identify the supporting sentence and surrounding paragraph for a requirement | ⬜ | |
| 1.4 | Compare the two versions | ⬜ | |
| 1.5 | Mark changed or missing evidence as **Needs review** | ⬜ | |
| 1.6 | Create sample (fictional) notices | ⬜ | |

**Target output:**
> "The sentence about accepting semester marksheets has changed."

**Done when:** Given two PDFs, the backend returns the changed evidence with old text, new text, and a **Needs review** state. Unreadable files return **Unavailable**, never "unchanged".

**Blockers:** _None_

---

## 4. Person 2: Planning and Agent Logic

**Owner:** `@name` · **Status:** ⬜ · **Main job:** Decide how the change affects the user's plan.
**Tools:** Python, SQLite, an LLM API or local model

| # | Task | Status | Link |
|---|---|---|---|
| 2.1 | Store applications, requirements, deadlines, and document status | ⬜ | |
| 2.2 | Identify which applications depend on the changed requirement | ⬜ | |
| 2.3 | Create possible plans for **accepted / rejected / unknown** cases | ⬜ | |
| 2.4 | Estimate the latest useful time to receive clarification | ⬜ | |
| 2.5 | Generate a clarification question for the user to review | ⬜ | |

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
| **1** | Create sample notices and PDF extraction | Design application and requirement data | Design website screens | ⬜ |
| **2** | Compare original and updated text | Connect requirements to applications | Build upload and dashboard pages | ⬜ |
| **3** | Mark changed evidence for review | Build possible plans and timing estimate | Connect frontend to backend | ⬜ |
| **4** | Test missing and unchanged sentences | Test accepted, rejected, unknown cases | Display source changes and plans | ⬜ |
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
| Upload two PDF versions | P3 → P1 | ⬜ | |
| Change event (changed evidence, old and new text) | P1 → P2 | ⬜ | |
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
| Supporting sentence removed | P1 | ⬜ | ⬜ |
| Sentence stays, surrounding condition changes | P1 | ⬜ | ⬜ |
| Only whitespace or formatting changes (should not alarm) | P1 | ⬜ | ⬜ |
| Updated file unreadable (shows **Unavailable**) | P1 | ⬜ | ⬜ |
| Deadline changes | P2 | ⬜ | ⬜ |
| Accepted, rejected, and unknown cases each give a plan | P2 | ⬜ | ⬜ |
| Unclear requirement stays **Unknown** | P2 | ⬜ | ⬜ |
| Two sources conflict | P2 | ⬜ | ⬜ |
| Document added after an earlier uncertainty | All | ⬜ | ⬜ |

> No evaluation results are claimed until these tests run.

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
| Frontend waits on backend | P3 builds against mock JSON until real endpoints exist |
| Planner waits on change detection | P2 uses hard-coded sample change events until P1 delivers |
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

### Day `_` · `YYYY-MM-DD`

- **P1:** done / next / blocked
- **P2:** done / next / blocked
- **P3:** done / next / blocked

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