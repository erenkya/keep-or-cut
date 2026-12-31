from dataclasses import dataclass, field
from datetime import date, timedelta
from itertools import count


@dataclass
class Member:
    id: int
    name: str
    email: str
    phone: str
    password_hash: str
    role: str = "member"
    calendar_token: str = ""
    sms_opt_out: bool = False
    balance: int = 0


@dataclass
class Tool:
    id: int
    name: str
    category: str
    staff_notes: str = ""
    retired: bool = False


@dataclass
class Loan:
    id: int
    tool_id: int
    member_id: int
    due: date = field(default_factory=lambda: date.today() + timedelta(days=14))
    returned: bool = False


members: dict[int, Member] = {}
tools: dict[int, Tool] = {}
loans: dict[int, Loan] = {}
sessions: dict[str, int] = {}
reset_tokens: dict[str, int] = {}

member_ids = count(1)
tool_ids = count(1)
loan_ids = count(1)
