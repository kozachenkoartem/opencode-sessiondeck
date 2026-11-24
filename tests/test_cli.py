import json
import os
import subprocess
import sys

from sessiondeck.registry import Registry
from sessiondeck.state import State
from tests.test_registry import binding


def test_invalid_json_envelope_and_state_reopen(tmp_path):
    env = os.environ | {"SESSIONDECK_STATE_DIR": str(tmp_path / "state")}
    result = subprocess.run([sys.executable, "-m", "sessiondeck", "api", "v1", "register"],
                            input="not json", text=True, capture_output=True, env=env)
    assert result.returncode == 2
    assert json.loads(result.stdout)["error"]["code"] == "invalid_input"
    result = subprocess.run([sys.executable, "-m", "sessiondeck", "api", "v1", "list"],
                            text=True, capture_output=True, env=env)
    assert result.returncode == 0
    assert json.loads(result.stdout)["data"] == []


def test_start_needs_directory_or_session_before_provisioning(tmp_path):
    state = tmp_path / "state"
    result = subprocess.run([sys.executable, "-m", "sessiondeck", "start"],
                            text=True, capture_output=True, env=os.environ | {"SESSIONDECK_STATE_DIR": str(state)})
    assert result.returncode == 2
    assert "--directory" in result.stderr and "--session" in result.stderr
    assert not state.exists()


def test_status_updates_only_the_current_managed_pane(tmp_path):
    state = tmp_path / "state"
    registry = Registry(State(state))
    session = registry.register(*binding(tmp_path))
    env = os.environ | {
        "SESSIONDECK_STATE_DIR": str(state),
        "TMUX_PANE": session.binding.pane_id,
        "TMUX": f"{session.binding.socket_path},123,0",
    }

    result = subprocess.run([sys.executable, "-m", "sessiondeck", "api", "v1", "status", "--text", "Running tests"],
                            text=True, capture_output=True, env=env)

    assert result.returncode == 0
    assert json.loads(result.stdout)["data"] == {"deck_id": session.deck_id, "status": "Running tests"}
    assert registry.get(session.deck_id).status_message == "Running tests"


def test_status_rejects_matching_pane_from_another_tmux_server(tmp_path):
    state = tmp_path / "state"
    registry = Registry(State(state))
    session = registry.register(*binding(tmp_path))
    env = os.environ | {
        "SESSIONDECK_STATE_DIR": str(state),
        "TMUX_PANE": session.binding.pane_id,
        "TMUX": "/tmp/unmanaged-server,123,0",
    }

    result = subprocess.run([sys.executable, "-m", "sessiondeck", "api", "v1", "status", "--text", "Wrong server"],
                            text=True, capture_output=True, env=env)

    assert result.returncode == 4
    assert json.loads(result.stdout)["error"]["code"] == "not_managed"
    assert registry.get(session.deck_id).status_message == ""
