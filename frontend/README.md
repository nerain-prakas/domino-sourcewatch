# Domino SourceWatch

For the local hackathon app, double-click **Start SourceWatch.cmd** in the repository root. It checks setup and serves both frontend and backend at `http://127.0.0.1:8765`. The instructions below also describe the separate developer workflow.


A warm editorial landing page connected to the existing SourceWatch dashboard and workspace.

## Run locally

```sh
npm install
npm run dev
```

Open the local Vite URL. The landing page is at `/`; use an **Explore SourceWatch** button to open `/dashboard`. That route loads the preserved original dashboard and workspace from `src/legacy/app.js` and `src/legacy/styles.css` in an isolated frame, with a link back to the landing page.

## Verify

```sh
npm test
npm run build
```

The landing artwork uses Three.js and React Three Fiber. Dashboard content and its existing interactions come from the project’s original client side app.

## Backend connection

Start the FastAPI server on `127.0.0.1:8000` as described in `../backend/README.md`, then run Vite. The Vite development server proxies `/api` to it. Create an application on the dashboard, then upload the original notice in **Document Upload** and review the extracted sentences. After saving a reviewed requirement, upload an updated PDF using the tracked-source comparison. Application impact, review, plans, timing and comparison history use saved API data. Monitoring and notifications are not implemented. The proxy is for local development, not the static production build.

Use **Application Impact** to link an existing requirement to another application. Under **Document Upload**, choose a tracked requirement to compare a later PDF version; **Activity Timeline** can reopen earlier results. Timing assumptions for a newly linked application are currently unknown.

## Try the fictional demo

1. Start the backend and frontend, open the workspace, and create an application with a future deadline.
2. In **Document Upload**, scan `../backend/demo/notices/original.pdf`, choose the sentence `Individual semester marksheets are accepted.`, select the application, and save your reviewed requirement.
3. Compare `../backend/demo/notices/updated.pdf` using the tracked-source comparison.
4. Open **Application Impact** to review the result, edit the requirement, link other applications, or adjust timing assumptions. Open **Possible Plans** for conditional next steps and a draft question.

The notices are fictional. Timing is an estimate in calendar days, not a deadline guarantee; messages are never sent automatically.

## Linked notices and local AI

Start Ollama and install a model, then create an application and open **Document Upload**. Use **Find sources** to search for possible notices; the application name and organization are sent to Bing, and local AI highlights potentially relevant titles. Results may be irrelevant or empty. Open the source and verify the organization and current version yourself before confirming its link. You can also paste a public HTTPS link directly. The app uses the first installed Ollama model on this computer; notice text is sent only to the local Ollama service. Review each suggestion against its source sentence and paragraph, edit the description if needed, and save your reviewed requirements. All extracted sentences remain available because AI can miss or misinterpret rules.

For linked sources, the database stores the URL, hash, and reviewed evidence quotes and context, but not the full PDF or extracted document text. Linked notices are checked automatically about one minute after the backend starts and then every six hours while it is running; a manual check is also available. An inaccessible notice is marked unavailable. Search does not verify an official link. Static HTML webpages, PDFs, and direct images are supported; private networks, non-443 ports, and notices larger than 15 MB are rejected.

The separate upload option still stores extracted PDF text locally and is available for offline/manual comparison. Candidate selections are held on the page until saved. OCR uses the local Tesseract installation and English language data for image files and scanned PDF pages; OCR is approximate. PDFs are limited to 50 pages, with OCR limited to 20 pages. Dynamic JavaScript pages, sign-in-only pages, some layouts are not supported. Large embedded notice images with explicit dimensions are now fetched and OCR-read, including the LICET recruitment page. Images without dimensions or with unusual lazy-loading markup may require their direct image link.

For an image-based webpage notice, paste the webpage URL into the main notice form, choose the application, and select **Read notice and find requirements**. The review section links to detected original images so you can check OCR text. Search and file upload are optional expandable tools.
