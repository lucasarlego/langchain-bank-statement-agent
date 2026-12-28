"""Who is logged in. Comes from the system on every run and never changes during it."""

from dataclasses import dataclass


@dataclass
class Session:
    account_id: str
