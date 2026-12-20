# GuardianRoute

A school transport interface prototype with four workspaces: conductor, parent, school administrator, and bus or van owner. It includes responsive HTML/CSS/JavaScript screens, saved light and dark appearance, and a Python/SQLite preview server with fictional student and vehicle records.

## Run a local review

You need Python 3.12 and either a downloaded copy of this repository or Git. If you have repository access, clone it:

```sh
git clone https://github.com/sumedhmanetech-gif/EDI-2.git
cd EDI-2
```

If you received the ZIP, extract it and open a terminal in the extracted folder containing server.py.

**macOS or Linux**

```sh
python3 server.py
```

**Windows**

```powershell
py -3 server.py
```

Open <http://127.0.0.1:8766/> in a browser on the same computer. Leave the terminal running. Stop it with Ctrl+C.

Each installation generates four separate local demo credentials at first launch. The account names are conductor, parent, school and owner. Open the generated .demo-accounts.json file locally to find each password. You can view it in a terminal with `cat .demo-accounts.json` on macOS/Linux or `Get-Content .demo-accounts.json` in PowerShell. This file is excluded from Git. The same applies to the local SQLite trip database.

Switch roles by signing out and signing in as a different account. The sun/moon button changes appearance. The demo backend stores local trip records and supports assignments, trip history, exception review and permitted device location updates.

## Optional face recognition setup

The sign-in screens, dashboards and local database use only Python's standard library. Face recognition additionally needs its packages, model files and local enrolment records.

From the project folder on macOS/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r recognition/requirements.txt
```

On Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r recognition\requirements.txt
```

If you choose to test recognition, use consenting adults and fictional student identities. The preview database expects the face labels Diana, Bob and Charlie for its sample student records. Add your own approved test photos in matching folders under recognition/dataset/ and run the enrolment script with the virtual environment's Python:

```sh
python recognition/enroll.py
```

On Windows, substitute `.\.venv\Scripts\python.exe` for `python`. When using an alternative face label, configure the matching fictional identity in the local preview database before testing. Any required pretrained models are downloaded and checked by the recognition module during setup. Restart the preview server using the virtual environment's Python.

Biometric photos, embedding records, passwords and local databases are deliberately excluded from the shared code. Without enrolment records, the recognition check cannot identify a person, but the other interface screens can still be reviewed.

## Backend and maps integration

Read [FRONTEND.md](FRONTEND.md) for the Python endpoint and state schemas, individual student ride lifecycle and location-feed contract. The local server is a review implementation. The team's final backend must supply individual account permissions, a shared database and vehicle assignment data. The map displays illustrative stops or the latest reported position. A bus-mounted GPS feed, full mapping integration, ETA and notification delivery still need the team's services.

Keep the local review server bound to localhost and use fictional data for demonstrations.
