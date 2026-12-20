# GuardianRoute frontend handoff

## Run the local review version

Open the project’s `Open GuardianRoute.command` launcher, or run `python server.py` from EDI-2 using the prepared Python environment. Visit http://127.0.0.1:8766. The existing local Python server supplies fictional review data.

Select the role on sign-in. The local preview generates passwords for the role accounts `conductor`, `parent`, `school` and `owner` in the ignored .demo-accounts.json file on first launch. Your teammate’s backend should provide individual accounts and role permissions.

## Frontend files

- `login.html` renders the role selector and login form.
- `index.html` contains the shared design, role-specific dashboard layouts and browser-side interactions.
- `app.webmanifest` and the app icons provide the browser's app installation metadata.

The interface uses HTML, CSS and JavaScript. The system font stack uses the native platform UI font. Each page includes a light/dark appearance switch, with the preference saved in local browser storage. All dashboard records and mutations use Python endpoints. The backend supplies the authenticated role by replacing `SIGNED_IN_ROLE` with a role key before serving the dashboard.

## Python integration contract

| Endpoint | Request | Expected response |
| --- | --- | --- |
| GET / | Session cookie when available | Login HTML or dashboard HTML with authenticated role |
| POST /login | Form fields role, username, password | 303 redirect with session cookie on success |
| POST /logout | Session cookie | 303 redirect to sign-in |
| GET /state | Session cookie | JSON arrays students, vehicles, trips, events, alerts filtered by authenticated account |
| POST /recognize | Raw JPEG or PNG bytes | JSON status, attempts, optional name, student ID, assigned_route (vehicle identifier for existing local API) |
| POST /action | JSON object with op and required fields | JSON ok on success, error message on failure |

### Dashboard data

- students — id, name, vehicle.
- vehicles — id, route, driver (and any authorised supplementary fields).
- trips — id, vehicle, started, ended, lat, lon, located. Times are Unix seconds; ended is null for an active trip. Coordinates and location time may be null.
- events — trip, student, name, kind (board or exit), method (face or manual), at.
- alerts — id, trip, student, reason, at, note, reviewer.

Recognition statuses are correct_bus, wrong_bus, unknown, no_face, multiple_faces and unassigned. The front end shows the returned status and sends valid boarding or exit actions. The backend must be the authority for assignments, verification checks and authorisation.

Action payloads:

- start, end — no additional fields in the current single-vehicle demo.
- board, exit — student and method.
- location — lat and lon. Phone GPS sharing also sends optional source (phone) and trip (active vehicle trip ID). The local Python demo accepts coordinates; the final backend should bind them to the supplied active trip and enforce the account’s vehicle permissions.
- assign — student and vehicle.
- review — id and note.

## What the four screens provide

- Conductor — trip controls, photo and camera recognition, automatic check results, manual verification after three unknown checks, roster, journey history and one-time or foreground phone GPS sharing.
- Parent — linked children, latest boarding/exit status, vehicle/route, event timeline and reported position.
- School — searchable roster, assignment changes, review notes for exceptions, vehicles, trip history and attendance records.
- Owner — assigned fleet, active-trip status, drivers, route and location view.

The current local backend supports these demo workflows. To connect the final backend, agree on the API schema, session mechanism, identity/assignment rules, timestamp format and error codes. The final backend needs to enforce user-specific access. Route stops currently have illustrative Pune names, so replace them with backend-provided stop data. Browser phone GPS sharing uses permission-based position updates during an active trip. Continuous background GPS, the bus-mounted hardware feed, routing ETA, notification delivery, full offline synchronisation and guardian-confirmed handover need separately agreed API support.

## Local verification

Using an isolated copy of the local Python server with sample records, browser testing covered all four sign-ins, known photo boarding and exit across separate sessions, wrong-vehicle alert, school review/search, manual fallback after three unknown results, missing-exit alert, map selector and coordinate display, and simulated camera permission/start/stop. All four layouts were checked at 390px. Google Maps tiles were stubbed during automated tests. Real device camera and GPS accuracy and the teammate’s final API have yet to be verified.


## Vehicle trip and individual student ride

A vehicle carries multiple students and continues along its route after individual students exit.

1. Conductor starts the vehicle trip.
2. When a student boards and recognition or manual verification is accepted, record boarding for that student's trip ID. That student's ride begins.
3. While the student is on board, the parent interface displays Ride in progress and the boarding time.
4. When the student exits and the event is recorded, their individual ride ends. Display Ride completed with boarding and exit times. The parent map ceases displaying the vehicle's reported coordinates for that completed ride unless another linked child still needs tracking.
5. Other students remain in progress until their respective exit events. End the vehicle trip after its run is complete. Missing exit records require school review.

A bus-mounted GPS unit can report coordinates and timestamps through the Python backend, or the conductor can select Share phone GPS. The browser asks permission and sends location reports during an active trip. The toggle is stopped when the trip ends or the page closes; foreground browsers may suspend updates. The dashboard should consume a common location record with vehicle/trip ID, coordinates, timestamp and source. Your teammate can implement the tracker feed using that contract and enforce tracking access according to linked student ride state. The local backend currently stores the latest latitude, longitude and timestamp; hardware and source metadata are pending.
