from dataclasses import dataclass


@dataclass(frozen=True)
class Key:
    key_id: str


@dataclass(frozen=True)
class Locked:
    key_id: str = ""
