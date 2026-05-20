from dataclasses import dataclass


@dataclass(frozen=True)
class Damage:
    amount: int


@dataclass(frozen=True)
class LethalDamage:
    pass


@dataclass(frozen=True)
class Health:
    current: int
    max: int


@dataclass(frozen=True)
class Dead:
    pass
