"""Reset a user's password directly in the database (dev helper, no email flow).

Run from the notes-api project root:
    .venv/Scripts/python.exe -m scripts.reset_password you@example.com
"""

import sys
from getpass import getpass

from app.core.db import SessionLocal
from app.sql.user import get_user_by_email
from app.util.user import hash_password

if len(sys.argv) != 2:
    sys.exit("Usage: python -m scripts.reset_password <email>")

email = sys.argv[1]
db = SessionLocal()
try:
    user = get_user_by_email(db, email)
    if user is None:
        sys.exit(f"No user with email {email}")

    new_password = getpass("New password: ")
    if not new_password:
        sys.exit("Password can't be empty")
    if getpass("Confirm new password: ") != new_password:
        sys.exit("Passwords didn't match -- nothing changed")

    user.hashed_password = hash_password(new_password)
    db.commit()
    print(f"Password updated for {email}")
finally:
    db.close()
