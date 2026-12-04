"""Robot Framework keyword library: the 'page object' for the ECU session.

Tests talk to the ECU only through these keywords. To point the suites at a real
test bench, replace the transport in `_send` and keep the keywords unchanged.
"""

from __future__ import annotations

from robot.api.deco import keyword, library

from ecu_sim.simulated_ecu import (
    DID_DRL_LEVEL,
    DID_SW_VERSION,
    LAMP_IO_DID,
    LAMP_STATE_DID,
    LAMPS,
    ROUTINE_LAMP_SELF_TEST,
    SimulatedEcu,
)

_LAMP_STATE_DID = {name: did for did, name in LAMP_STATE_DID.items()}
_LAMP_IO_DID = {name: did for did, name in LAMP_IO_DID.items()}


def _hex(data: bytes) -> str:
    return " ".join(f"{b:02X}" for b in data)


@library(scope="TEST", auto_keywords=False)
class EcuLibrary:
    def __init__(self):
        self._ecu = SimulatedEcu()
        self.last_response = b""
        self.transcript: list[str] = []

    # -- transport -------------------------------------------------------
    def _send(self, *request: int) -> bytes:
        self.last_response = self._ecu.handle(bytes(request))
        self.transcript.append(f"-> {_hex(bytes(request))}   <- {_hex(self.last_response)}")
        return self.last_response

    def _positive(self, *request: int) -> bytes:
        response = self._send(*request)
        if response[0] == 0x7F:
            raise AssertionError(
                f"Expected positive response to {_hex(bytes(request))}, got {_hex(response)}"
            )
        return response

    # -- session ---------------------------------------------------------
    @keyword("Switch To Extended Session")
    def switch_to_extended_session(self):
        self._positive(0x10, 0x03)

    @keyword("Switch To Default Session")
    def switch_to_default_session(self):
        self._positive(0x10, 0x01)

    @keyword("Send Tester Present")
    def send_tester_present(self):
        assert self._positive(0x3E, 0x00) == bytes([0x7E, 0x00])

    # -- lamps (high level) ---------------------------------------------
    @keyword("Lamp Names")
    def lamp_names(self):
        return list(LAMPS)

    @keyword("Force Lamp ${lamp} ${state}")
    def force_lamp(self, lamp, state):
        value = 1 if str(state).upper() == "ON" else 0
        did = _LAMP_IO_DID[lamp]
        self._positive(0x2F, did >> 8, did & 0xFF, 0x03, value)

    @keyword("Release Lamp ${lamp}")
    def release_lamp(self, lamp):
        did = _LAMP_IO_DID[lamp]
        self._positive(0x2F, did >> 8, did & 0xFF, 0x00)

    @keyword("Lamp State Of ${lamp}")
    def lamp_state_of(self, lamp):
        return "ON" if self.read_did(_LAMP_STATE_DID[lamp])[0] else "OFF"

    @keyword("Lamp ${lamp} Should Be ${expected}")
    def lamp_should_be(self, lamp, expected):
        actual = self.lamp_state_of(lamp)
        assert actual == expected.upper(), f"Lamp {lamp}: expected {expected}, got {actual}"

    # -- diagnostics (service level) ------------------------------------
    @keyword("Read Did")
    def read_did(self, did):
        did = int(did, 0) if isinstance(did, str) else did
        response = self._positive(0x22, did >> 8, did & 0xFF)
        return response[3:]

    @keyword("Software Version")
    def software_version(self):
        return self.read_did(DID_SW_VERSION).decode("ascii")

    @keyword("Write Drl Level")
    def write_drl_level(self, level):
        level = int(level)
        self._positive(0x2E, DID_DRL_LEVEL >> 8, DID_DRL_LEVEL & 0xFF, level)

    @keyword("Drl Level")
    def drl_level(self):
        return self.read_did(DID_DRL_LEVEL)[0]

    @keyword("Start Lamp Self Test")
    def start_lamp_self_test(self):
        response = self._positive(0x31, 0x01, ROUTINE_LAMP_SELF_TEST >> 8, ROUTINE_LAMP_SELF_TEST & 0xFF)
        return response[4]

    @keyword("Lamp Self Test Result")
    def lamp_self_test_result(self):
        response = self._positive(0x31, 0x03, ROUTINE_LAMP_SELF_TEST >> 8, ROUTINE_LAMP_SELF_TEST & 0xFF)
        return response[4]

    # -- raw access and negative responses ------------------------------
    @keyword("Send Request")
    def send_request(self, *bytes_as_hex):
        return _hex(self._send(*[int(b, 16) for b in bytes_as_hex]))

    @keyword("Last Response Should Be")
    def last_response_should_be(self, *bytes_as_hex):
        expected = bytes(int(b, 16) for b in bytes_as_hex)
        assert self.last_response == expected, f"Expected {_hex(expected)}, got {_hex(self.last_response)}"

    @keyword("Last Response Should Be Negative With Code")
    def last_response_negative(self, nrc):
        expected = int(nrc, 16)
        r = self.last_response
        assert len(r) == 3 and r[0] == 0x7F, f"Not a negative response: {_hex(r)}"
        assert r[2] == expected, f"Expected NRC 0x{expected:02X}, got 0x{r[2]:02X}"
