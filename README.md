# GuardianRoute — Conductor interface

A local prototype for the conductor's boarding workflow. The interface checks a selected photo against the existing EDI face recognition demo and shows an illustrative vehicle assignment.

## Run locally on this Mac

Keep this folder next to the existing EDI folder, .edi-venv, and mac_recognize.py in the project directory. Run:

    .edi-venv/bin/python EDI-2/server.py

Open http://127.0.0.1:8766 in a browser. The original repository provides the face-recognition code and records. These dependencies are not included in this repository. This prototype uses fictional route assignments and does not authenticate users, save attendance, or verify real vehicle assignments.

Future work includes parent, school or college, and transport-owner interfaces.
