"""Regression tests for BaseDevice.available and st.healthCheck handling.

See https://github.com/LF2b2w/utec-py/ (available property, device.py) —
a missing/absent st.healthCheck.status was previously treated the same as
an explicit "Offline" report, marking devices unavailable on an otherwise
successful poll.
"""

from unittest.mock import MagicMock

from utec_py.devices.device import BaseDevice

DISCOVERY_DATA = {
    "id": "test-device-1",
    "name": "Test Switch",
    "handleType": "utec-switch",
}


def _make_device() -> BaseDevice:
    return BaseDevice(DISCOVERY_DATA, api=MagicMock())


def _state_data(states):
    return {"states": states}


def test_available_true_when_health_check_online():
    device = _make_device()
    device._state_data = _state_data(
        [{"capability": "st.healthCheck", "name": "status", "value": "Online"}]
    )
    assert device.available is True


def test_available_false_when_health_check_explicitly_offline():
    device = _make_device()
    device._state_data = _state_data(
        [{"capability": "st.healthCheck", "name": "status", "value": "Offline"}]
    )
    assert device.available is False


def test_available_true_when_health_check_missing_from_states():
    device = _make_device()
    device._state_data = _state_data(
        [{"capability": "st.lock", "name": "lockState", "value": "Locked"}]
    )
    assert device.available is True


def test_available_true_when_health_check_status_is_none():
    device = _make_device()
    device._state_data = _state_data(
        [{"capability": "st.healthCheck", "name": "status", "value": None}]
    )
    assert device.available is True


def test_available_true_when_health_check_status_is_unrecognized():
    device = _make_device()
    device._state_data = _state_data(
        [{"capability": "st.healthCheck", "name": "status", "value": "SomeNewStatus"}]
    )
    assert device.available is True


def test_available_false_when_no_state_data_yet():
    device = _make_device()
    assert device._state_data is None
    assert device.available is False
