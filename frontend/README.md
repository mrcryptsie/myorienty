MyOrienty frontend

Files:
- index.html : Single-page UI for demoing recommendations.
- styles.css : Styling and branding (Montserrat font).
- app.js : Minimal interactive logic in mock mode (simulates progress + recommendations + feedback).
- logo.svg : Brand logo used in the header.

How to run locally:
- Serve the `frontend/` directory using any static server. Example (from a bash shell):
  python -m http.server --directory frontend 8000

Switching from mock to real backend:
- In `app.js`, replace `mockRecommendations()` with a fetch() call to your backend recommendation endpoint (e.g., `/api/recommend`).
- Send the form payload as JSON to the backend and expect a JSON array of recommendations in response.
- Update `handleFeedback()` to POST to `/api/feedback` with {id, feedback, user_id?}.

Notes:
- This is intentionally framework-free and small; it can be integrated into a React/Vue app later if desired.
- Montserrat is loaded via Google Fonts in `index.html`.
- Keep CORS in mind if serving backend from a different host/port.