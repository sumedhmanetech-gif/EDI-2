# GuardianRoute interface prototype

A local interactive demonstration with conductor, parent, school and transport-owner workspaces. Sign in with the account for the workspace you want. Sign out to change roles. The animated route and van are illustrations. All trip data is fictional, held in browser memory and cleared on refresh. Each installation creates four local demo accounts. GPS, notification delivery, database storage and attendance history are pending.

In the conductor workspace, choosing a photo uses the locally installed recognition engine and local face records. Correct and wrong bus results rely on fictional assignments in server.py. The scenario buttons do not run recognition.

## Run locally

Install Python 3.12 and run these commands from the EDI-2 folder.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r recognition/requirements.txt
    python server.py

Open http://127.0.0.1:8766. On the first recognition check, missing models download from OpenCV Zoo and their checksums are verified.

Face records and photos are excluded from Git. To create your own records, place photos of consenting adults in recognition/dataset/Name/, then run from the recognition folder

    ../.venv/bin/python enroll.py

Update the demo assignments in server.py for those names. Do not use the prototype for real boarding decisions.

On first start, the server creates .demo-accounts.json in this folder with a password for each account. Open it locally to read the password. The account name is the role key (conductor, parent, school or owner). Keep this file private. Google Maps in the parent and fleet views displays Pune as an example service area and requires internet access.
