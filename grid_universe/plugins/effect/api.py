from grid_universe.plugins.effect.components import TimeLimit, UsageLimit


def limit_components(
    *,
    time: int | None = None,
    usage: int | None = None,
) -> tuple[object, ...]:
    components: list[object] = []
    if time is not None:
        components.append(TimeLimit(amount=time))
    if usage is not None:
        components.append(UsageLimit(amount=usage))
    return tuple(components)


__all__ = ["limit_components"]
