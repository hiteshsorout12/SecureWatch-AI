# SecureWatch AI — patch: 11-item fix pass

This is a **patch**, not the full project — it only contains the files
that changed or were added. Copy each file into your project at the
same relative path, overwriting the existing one (auth_guard.js is
renamed to auth-guard.js — delete the old auth_guard.js after copying).

## Files in this patch

```
app.py                                  - registers the live-audio blueprint, imports fix
server.py                               - SSL cert path now configurable via .env
requirements.txt                        - +google-auth
run_all.py                              - NEW: run server + agent with one command
NETWORK_ACCESS.md                       - NEW: remote-access options (read this for item 10)
migrations/add_google_id.sql            - NEW: DB migration for Google sign-in
models/user.py                          - +google_id column
api/auth_routes.py                      - +POST /auth/signup, +POST /auth/google
api/live_audio_routes.py                - fixed a crash (imported a deleted module)
dashboard/frontend/auth-guard.js        - renamed from auth_guard.js (fixes the login-wall bug)
dashboard/frontend/location.html        - auth guard + logout added; map fixes; id fixes
dashboard/frontend/location.js          - map tiles switched; city/country field bug fixed
dashboard/frontend/history.html         - logout button added
dashboard/frontend/index.html           - record + volume/mute controls added to Live Audio
dashboard/frontend/login.html           - signup form + Google sign-in button added
dashboard/frontend/login.js             - signup + Google sign-in wired up
dashboard/frontend/webrtc.js            - recording/volume/mute logic
dashboard/frontend/evidence.html        - stat cards, lightbox, metadata modal
dashboard/frontend/evidence.js          - lightbox + modal logic, stats calculation
dashboard/frontend/style.css            - new styles for all of the above
```

## Setup steps after copying files in

1. **Delete the old file**: `dashboard/frontend/auth_guard.js` (the
   underscore one) — it's replaced by `auth-guard.js`.

2. **Install new Python packages**:
   ```
   pip install google-auth
   ```
   (also add them to `requirements-current.txt` if that's the file you
   actually install from — this patch only touched `requirements.txt`)

3. **Database migration** (only if your database already existed
   before this patch):
   ```
   psql -U <DB_USER> -h <DB_HOST> -p <DB_PORT> -d <DB_NAME> -f migrations/add_google_id.sql
   ```
   Brand-new databases don't need this — the column is already in
   `models/user.py`.

4. **Google sign-in (optional)** — the signup form and email/password
   login work with no setup. If you also want the "Sign up with
   Google" button to actually appear:
   - Create an OAuth Client ID (type "Web application") at
     https://console.cloud.google.com/apis/credentials
   - Add your server's URL under "Authorized JavaScript origins"
   - Put that client ID in **two** places:
     - `.env`: `GOOGLE_CLIENT_ID=<your client id>`
     - `dashboard/frontend/login.js`: the `GOOGLE_CLIENT_ID` constant near the top
   - Leave both blank and the Google button just stays hidden — everything
     else still works.

5. **Remote access from outside your network (item 10)** — read
   `NETWORK_ACCESS.md` for the current options and setup steps.

6. **Running everything together (item 1)** — use `python run_all.py`
   instead of running `server.py` and `agent/agent.py` in two separate
   terminals. Your existing Windows Service / Scheduled Task setup
   (`service/`, `services/startup_service.py`) is still there and is
   still the right choice for "start automatically on boot."

## What to test

- Open the site while logged out → should now redirect to `/login`
  immediately on every page (previously some pages rendered before
  redirecting, or never redirected at all).
- `/location` → zoom into your area, you should now see street/locality
  labels, and the City/Country fields should populate.
- Create an account from the login page's "Create an account" link.
- On the dashboard, start listening to live audio, then try the new
  Record button (downloads a .webm clip) and the volume slider/mute
  button.
- `/evidence` → stat cards at top, click a photo for a lightbox instead
  of a new tab, click "Info" for a modal instead of a browser alert.
- Remote page's Shutdown/Restart/Sleep buttons — unchanged, already
  fine.