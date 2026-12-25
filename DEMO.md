# Local hackathon demo

1. Start Ollama, then double-click **Start SourceWatch.cmd**. Keep its window open.
2. Open http://127.0.0.1:8765/dashboard.
3. For a ready-made fictional change, run from the repository root:
   `backend\.venv\Scripts\python.exe backend/demo/check_changed_notice.py`
4. In **Source Changes**, select **Changed notice demo - original.pdf**. Show the transcript changing to consolidated transcript and identity proof remaining unchanged. The transcript affects two applications.
5. Open **Dashboard**: both demo applications have one requirement needing review.
6. Open **Application Impact**, expand **Review / edit** for the transcript, choose a reviewed status, and save. This is a fictional demonstration decision.
7. Return to **Dashboard** and **Possible Plans** to show the updated counts, statuses, and next actions. Deadlines remain unchanged.

For the AI portion, add an application, paste an official notice URL in **Document Upload**, verify the source, and extract requirements. Show the original quote and image where available, edit a suggestion, then explicitly review and save. Local model analysis may take a few minutes; prepare this part before recording if needed.

Suggested 3-minute video: 20 seconds for the problem, 40 seconds for evidence-backed extraction/review, 60 seconds for a changed notice and affected applications, 40 seconds for review updating the plan, and 20 seconds for the local AI and monitoring limits.

The app is a single-user local prototype. Link checks require internet and run only while the backend is running. OCR and AI suggestions require human verification; no messages are sent automatically. Closing the browser does not stop the backend; Ctrl+C in the launcher does.
