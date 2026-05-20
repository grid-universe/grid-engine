from grid_universe.plugins.terminal.resources import TerminalState


def test_terminal_state_defaults_to_non_terminal() -> None:
    terminal = TerminalState()

    assert not terminal.win
    assert not terminal.lose
    assert terminal.message is None
