from dataclasses import dataclass


@dataclass
class TerminalState:
    win: bool = False
    lose: bool = False
    message: str | None = None
