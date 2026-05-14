from grid_universe.plugins.terminal.intents import LoseIntent, WinIntent


def test_terminal_intents_are_value_objects() -> None:
    assert WinIntent() == WinIntent()
    assert LoseIntent() == LoseIntent()
