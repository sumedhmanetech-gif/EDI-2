"""Local prototype accounts. Generate one password per role on first launch."""
import hashlib
import json
import os
import secrets
from pathlib import Path

ROLES = ('conductor', 'parent', 'school', 'owner')
FILE = Path(__file__).with_name('.demo-accounts.json')

def load_accounts():
    if not FILE.exists():
        accounts = {role: secrets.token_urlsafe(14) for role in ROLES}
        with os.fdopen(os.open(FILE, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w') as out:
            json.dump(accounts, out, indent=2)
    return {role: hashlib.sha256(password.encode()).digest()
            for role, password in json.loads(FILE.read_text()).items()}
