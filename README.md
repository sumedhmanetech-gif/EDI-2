# GuardianRoute conductor prototype

A local prototype that checks a selected photo using the OpenCV recognition code and displays fictional route assignments. It does not save attendance or verify real student assignments.

## Set up

Install Python 3.12, then in this folder run

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r recognition/requirements.txt
    python server.py

Open http://127.0.0.1:8766 in a browser. On the first recognition check, missing face models download from OpenCV Zoo and their checksums are verified.

Face records and photos are deliberately excluded from Git. Each team member needs to enrol consenting adults locally and build their own recognition records by placing photos in recognition/dataset/Name/ and running enrollment from the recognition folder. Without compatible records the app cannot identify an enrolled person. Demo route assignments in server.py must be updated to match the local test names.

Never upload face records or photos without the appropriate permission. This is a prototype and must not be used for real boarding decisions.
