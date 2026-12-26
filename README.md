# Domino SourceWatch

**When a notice changes, see which applications and plans need attention.**

SourceWatch is a single-user, local-first hackathon prototype for tracking requirements from official notices. It helps you review the evidence behind a requirement, compare an updated notice, and see the applications affected by that change. AI and OCR help find text; the user remains responsible for checking the source and deciding what it means.

| Start here | What it provides |
| --- | --- |
| [Public website](https://domino-sourcewatch.vercel.app/) | Landing page and local-app download |
| [Public demo](https://domino-sourcewatch.vercel.app/dashboard) | Fictional, browser-only interactive demonstration |
| [Download for local use](https://domino-sourcewatch.vercel.app/downloads/sourcewatch-local.zip) | Windows launcher, application source, built frontend and fictional examples |
| [Project status](STATUS.md) | Current progress, verification and limitations |

The public site is a static demo: it does not process real uploads or store personal AI settings. Download and run the local app to work with real notices. The public demo's changes are temporary and reset on reload.

## See SourceWatch in action

![Domino SourceWatch landing page](docs/screenshots/landing.png)

The [interactive demo](https://domino-sourcewatch.vercel.app/dashboard) uses fictional data. Select **Simulate notice change**, then review the shared requirement to see how a single change affects multiple applications.

![Fictional demo dashboard showing applications, review counts, deadlines and next actions](docs/screenshots/dashboard.png)

**Watch the narrated demo**

[![Watch the Domino SourceWatch demo on YouTube](https://img.youtube.com/vi/3X7MlYS_Yb8/hqdefault.jpg)](https://youtu.be/3X7MlYS_Yb8)

Select the preview to play the video on YouTube. The video production files are not included in this repository.

## The workflow

1. **Create an application.** On Dashboard, add the application, organization and available deadline. An application can represent a job, scholarship, admission or another process governed by a notice.
2. **Add the original notice.** In Document Upload, choose the application. Supply and confirm an official public HTTPS link, search for a candidate link, or upload the original PDF or image. This is the baseline against which later changes are compared.
3. **Review extracted requirements.** Inspect each suggested requirement and its supporting source text and context. Correct the description if necessary, choose the relevant application, explicitly mark it reviewed and save it. Suggestions are not authoritative; OCR and AI can be wrong.
4. **Connect shared requirements.** In Application Impact, link a tracked requirement to other applications when the same notice matters to them. Review and change the description or preparation estimates as needed.
5. **Check the updated notice.** For an uploaded baseline, choose its row under the updated notice section and upload the newer PDF or image. For a linked notice, check the saved link manually or keep the local app running for automatic checks. A saved baseline is needed before there is anything to compare.
6. **Inspect Source Changes.** Select the relevant notice and compare the original evidence and updated evidence in the table. Review which tracked requirements and applications are affected. A missing or different sentence means review is needed; it is not proof that a requirement was rejected.
7. **Review the impact and plan.** In Application Impact, review the shared requirement and choose the appropriate status. Dashboard counts and Possible Plans reflect the resulting status for linked applications. Confirm the official notice yourself before acting.

For example, a transcript requirement can be linked to two applications. If an updated notice changes the supporting sentence, the comparison flags the requirement for review and both applications show the impact. After you review the shared requirement, their statuses and suggested next actions update together.

## Pages and options

| Page or option | Purpose |
| --- | --- |
| **Landing page** | Introduces SourceWatch, opens the fictional demo and offers the local app download. |
| **Dashboard** | Lists applications, deadlines, requirements needing review and suggested next actions; add or edit applications here. |
| **Document Upload — original notice** | Add a confirmed public notice URL or upload a baseline PDF/image; review and save extracted requirements and their supporting text. |
| **Search for a notice** | Searches for candidate public sources using the application and organization. Open and verify the official notice before confirming it. Search can return no results. |
| **Check a linked notice** | View check history and select a linked source to check now. Automatic checks occur while the backend is running. |
| **Upload an updated notice** | Choose the original tracked notice and upload a newer file for comparison. |
| **Source Changes** | Shows tracked requirements, original and updated evidence, review state and affected applications. A failed or unavailable check is not the same as a confirmed change. |
| **Application Impact** | Shows affected applications and requirement statuses; connect a requirement to additional applications, adjust details and review the requirement. |
| **Possible Plans** | Shows conditional next steps, clarification drafts, timing estimates and other options. Remove a plan from an application or restore it without deleting the tracked requirement. Drafts are not sent automatically. |
| **Activity Timeline** | Shows recorded activity and comparison history. |
| **Settings** | Configure and test an Ollama or OpenAI-compatible AI endpoint, model and optional API key. Remote providers receive notice text only after the required acknowledgement. |
| **Guide** | Explains the local workflow inside the application. |

Status labels reflect reviewed evidence, not an eligibility decision. **Needs review** means the evidence or decision needs attention; **confirmed**, **rejected** and **unknown** record a user's review. Plans are conditional suggestions. Timing estimates use calendar days and do not calculate time zones or working days.

## Technology stack

| Area | Technologies | Role |
| --- | --- | --- |
| Languages | JavaScript, HTML, CSS and Python | Browser interface, backend and local launcher |
| Frontend | React, React Router and Vite | Landing page and application interface; Vite builds the frontend |
| Visuals | Three.js, React Three Fiber, Framer Motion, GSAP and Lucide | 3D visuals, animation and icons |
| Backend and API | FastAPI, Uvicorn and HTTPX | Local HTTP API, application server and outgoing HTTP requests |
| Database | SQLite (`backend/domino.db`) | Local applications, requirements and review records |
| Documents and OCR | PyMuPDF and Tesseract OCR | PDF text processing and recognition of text in images or scans |
| AI integrations | Ollama API or an OpenAI-compatible chat API | Optional requirement extraction using a configured model |
| Search and hosting | Bing search and Vercel | Candidate notice discovery; static public website and fictional demo |
| Testing | pytest, Python unittest and Node test runner | Backend and frontend checks |

The React frontend communicates with the local FastAPI backend over HTTP. The public Vercel demo uses fictional browser data and does not host the local database or process real documents.

## Run locally on Windows

1. Download the [local ZIP](https://domino-sourcewatch.vercel.app/downloads/sourcewatch-local.zip), extract it into a folder such as one on your Desktop, and keep its contents together. Alternatively, clone this repository.
2. Install **Python 3.11 or newer** and **Node.js 20 or newer** and make both available on PATH. The first setup needs internet to install project dependencies.
3. For local AI extraction, install and start [Ollama](https://ollama.com/), then download a model, for example `ollama pull qwen2.5:7b`. Model weights are not included in the ZIP.
4. For images and scanned PDFs, install Tesseract OCR with English language data. Add it to PATH or use the standard Windows installation path `C:\Program Files\Tesseract-OCR`.
5. Double-click **Start SourceWatch.cmd** in the extracted folder. It prepares the backend, installs frontend dependencies, builds the frontend, checks Ollama/model and Tesseract, and opens `http://127.0.0.1:8765`. First setup can take several minutes.
6. Keep the launcher window open while using the app and monitoring links. Press **Ctrl+C** in that window to stop it. Closing the browser tab alone does not stop the server.

**Setup SourceWatch.cmd** checks and prepares the installation without starting the app. Missing Ollama, a model or Tesseract does not necessarily prevent the app from opening, but the corresponding AI/OCR features need those components. The launcher does not install system software or download model weights for you.

In **Settings**, an Ollama example is endpoint `http://127.0.0.1:11434` and model `qwen2.5:7b`. For an OpenAI-compatible service, enter its API base URL (for example `https://your-server.example/v1`), model and optional key, acknowledge remote text transfer when prompted, save and test. The provider must support compatible JSON chat completions and the model-list test uses `/models`.

For command-line use, `python local_app.py --setup` prepares dependencies, `python local_app.py --check` checks them, and `python local_app.py --no-browser --port 8766` starts on another port. Use `python3` on macOS/Linux if appropriate; Windows is the tested launcher path.

## Data and privacy

- Applications, requirement records and reviewed evidence are stored in `backend/domino.db` on the local machine. Uploaded originals and versions are stored under `backend/documents/`, and uploaded notices can also retain extracted text.
- For linked notices, the application fetches content for analysis but retains the link, hash and short reviewed evidence/context rather than the full linked document. Checking a link requires internet access.
- AI settings and optional API keys are stored in `backend/local-settings.json` without encryption. Protect the computer and folder with operating-system access controls. Search sends the application name and organization to Bing; a configured remote AI provider receives text when explicitly acknowledged.
- Stop the app before backing up `backend/domino.db` and `backend/documents/` together. AI settings are separate; handle their backup as sensitive. There are no accounts, cloud synchronization or automatic encryption.
- The downloadable package excludes local databases, saved uploads, AI settings and keys. The public site has no shared backend for real documents or settings.

Linked sources are checked approximately one minute after startup and then every six hours **while the backend is running**. Checks do not run while it is stopped; no external notification or automatic email is sent.

## Demo and development

Use the public fictional demo for a quick walkthrough. For the local version, use the fictional notices in `backend/demo/notices/` or run the scripted scenario while the app is running:

```powershell
backend\.venv\Scripts\python.exe backend/demo/check_changed_notice.py
```

See [DEMO.md](DEMO.md) and [frontend/README.md](frontend/README.md) for more detail. The script creates labeled fictional records in the local database.

Developer checks:

```powershell
python -m unittest discover -s tests
cd backend
.\.venv\Scripts\python.exe -m pytest
cd ../frontend
npm test
npm run build
```

`python build_public.py` builds the static public site and clean downloadable ZIP under `public-site/`; install frontend dependencies first with `npm --prefix frontend ci`. Vercel serves the static landing page, demo and ZIP, not the local Python API.

## Limitations and future directions

This is a prototype, not legal advice or an automated eligibility decision. Verify sources, OCR text, AI suggestions and dates. Dynamic or authenticated websites, complex layouts and image-heavy tables may not extract reliably. Search results are unverified and may be empty. The local app must be running for scheduled checks; it has no sign-in, synchronization, notification delivery or automatic message sending.

Possible future improvements include better source discovery and OCR, richer change explanations, notifications, more AI providers, improved scheduling and deadline handling, encrypted settings and optional multi-user accounts/sync. These are ideas, not current features.

## License

A license has not yet been selected. Do not assume a license until the project adds one.
