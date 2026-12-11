"""Email the finished EPUB over SMTP: to a Send-to-Kindle address, or any inbox."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

MAX_BYTES = 45 * 1024 * 1024  # Send to Kindle's email limit is 50 MB in total


def build_message(epub: Path, title: str, sender: str, to: str, name: str = "my-mag") -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to
    msg["Subject"] = title
    msg.set_content(f"{title}\n\nSent by your {name} build.")
    msg.add_attachment(epub.read_bytes(), maintype="application", subtype="epub+zip", filename=epub.name)
    return msg


def send(epub: Path, title: str, *, user: str, password: str, to: str, host: str = "smtp.gmail.com", port: int = 465, name: str = "my-mag") -> None:
    if epub.stat().st_size > MAX_BYTES:
        raise ValueError(f"{epub} is {epub.stat().st_size} bytes — too large to email")
    msg = build_message(epub, title, user, to, name)
    with smtplib.SMTP_SSL(host, port, timeout=60) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)
