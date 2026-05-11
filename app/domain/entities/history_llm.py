from dataclasses import dataclass
from typing import Literal


@dataclass
class HistoryLLM:
    content: str
    role: Literal["user", "assistant"]
