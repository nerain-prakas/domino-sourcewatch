# Domino SourceWatch — project status

Last updated: 2026-12-25. This file describes the current hackathon prototype; see [README.md](README.md) for setup and the complete workflow.

## Current state

The application is a local, single-user workspace with a separately deployed public landing page and fictional demo. The core workflow connects an original notice, user-reviewed requirements, later comparisons, affected applications and conditional plans. Users should verify all sources and decisions themselves.

| Area | Status |
| --- | --- |
| Public site | Vercel landing page, fictional browser-only demo and local ZIP: https://domino-sourcewatch.vercel.app/ |
| Local launcher | Windows launcher prepares dependencies, checks Ollama/model and Tesseract, then serves the frontend and backend on `127.0.0.1:8765`. |
| Original notice | Public HTTPS links and uploaded PDFs/images can provide the baseline. Suggested requirements include supporting text and require user review before saving. |
| Extraction | Ollama or a configured OpenAI-compatible API can suggest requirements; OCR supports images and scanned PDFs, including relevant embedded webpage images. Accuracy depends on source and setup. |
| Discovery and monitoring | Search returns unverified candidate links. Linked sources can be checked manually and approximately every six hours while the backend runs. |
| Updated notice and changes | New file versions can be compared against a selected baseline. Source Changes shows original and updated evidence, tracked requirements and affected applications. |
| Dashboard, impact and plans | Tables show review counts, deadlines, impacts and conditional next steps. Requirements can be shared between applications and reviewed; plan rows can be removed and restored. |
| Settings and guide | Local AI endpoint/model/key settings and an in-app workflow guide are available. |
| Local storage | SQLite, uploaded notices and AI settings live on the user's computer. Linked sources retain URLs, hashes and reviewed evidence rather than full linked documents. |

## Verification and remaining work

Previous end-to-end checks used fictional original and changed notices to verify comparisons, shared impacts, review status, Dashboard counts and plan updates. The public demo and clean ZIP were also previously checked. These checks do not guarantee reliable extraction from every notice or external website; see the developer checks in the README to rerun tests.

- Validate usability with hackathon participants and test more real-world source layouts and OCR quality.
- Search results may be empty or misleading; users must confirm the official source. Dynamic or authenticated pages and complex images may not work reliably.
- Scheduled checks run only while the local backend is running. There are no external notifications, automatic messages, user accounts or cross-device sync.
- Plans and clarification dates are conditional guidance; timing uses calendar days rather than working days or timezone-aware calculations.
- SQLite data and locally saved AI credentials are not automatically encrypted. Remote AI endpoints receive notice text after the user acknowledges that transfer.
- Windows is the tested launcher path. macOS/Linux setup commands exist but have not received equivalent launcher testing.

Potential future work includes stronger OCR and source discovery, improved explanations and scheduling, notifications, additional AI providers, encrypted credentials and optional multi-user features. None should be presented as complete.

## Deployment and handoff

The public build is static and contains a fictional demo plus a clean local-app ZIP; it does not host the real-document API or a shared database. See the README for build, local setup, storage and backup instructions. Keep real documents, databases, API keys and personal information out of Git and public demo assets.
