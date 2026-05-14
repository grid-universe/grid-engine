from grid_universe.actions import Action, to_plugin_action
from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.doorkey.actions import UseKeyAction
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.pickup.actions import PickupAction


def test_to_plugin_action_maps_public_actions_to_plugin_actions() -> None:
    assert to_plugin_action(Action.RIGHT) == MoveAction("right")
    assert to_plugin_action(Action.PICK_UP) == PickupAction()
    assert to_plugin_action(Action.USE_KEY) == UseKeyAction()
    assert to_plugin_action(Action.WAIT) == WaitAction()


def test_to_plugin_action_keeps_plugin_actions() -> None:
    action = MoveAction("left")

    assert to_plugin_action(action) is action
