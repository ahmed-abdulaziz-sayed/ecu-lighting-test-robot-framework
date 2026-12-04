"""A very small in-process UDS (ISO 14229 style) simulator for a lighting control unit.

It answers four services plus session handling, with invented identifiers:

    0x10 DiagnosticSessionControl   0x22 ReadDataByIdentifier
    0x2E WriteDataByIdentifier      0x2F InputOutputControlByIdentifier
    0x31 RoutineControl             0x3E TesterPresent

Everything here is illustrative. Identifiers do not come from any real ECU.
"""

LAMPS = ["HB", "LB", "DRL", "PL", "TI", "SRP", "CL"]
# HB high beam, LB low beam, DRL daytime running light, PL position light,
# TI turn indicator, SRP stop/rear position, CL corner light.

LAMP_STATE_DID = {0x2001 + i: name for i, name in enumerate(LAMPS)}      # read only
LAMP_IO_DID = {0x3001 + i: name for i, name in enumerate(LAMPS)}         # IO control
DID_SW_VERSION = 0x2100                                                   # read only
DID_DRL_LEVEL = 0x2200                                                    # read/write, 0..100
ROUTINE_LAMP_SELF_TEST = 0xFF00

NRC_SERVICE_NOT_SUPPORTED = 0x11
NRC_SUBFUNCTION_NOT_SUPPORTED = 0x12
NRC_INCORRECT_LENGTH = 0x13
NRC_CONDITIONS_NOT_CORRECT = 0x22
NRC_REQUEST_OUT_OF_RANGE = 0x31
NRC_SERVICE_NOT_SUPPORTED_IN_SESSION = 0x7F


class SimulatedEcu:
    def __init__(self):
        self.reset()

    def reset(self):
        self.session = 0x01
        self.lamp_state = {name: 0 for name in LAMPS}   # what the ECU itself drives
        self.forced = {}                                  # lamp -> forced state (IO control)
        self.drl_level = 50
        self.self_test_result = None

    # -- helpers ---------------------------------------------------------
    @staticmethod
    def _negative(service, nrc):
        return bytes([0x7F, service, nrc])

    def _effective(self, lamp):
        return self.forced.get(lamp, self.lamp_state[lamp])

    def _needs_extended(self, service):
        if self.session != 0x03:
            return self._negative(service, NRC_SERVICE_NOT_SUPPORTED_IN_SESSION)
        return None

    # -- entry point -----------------------------------------------------
    def handle(self, request: bytes) -> bytes:
        if not request:
            return self._negative(0x00, NRC_INCORRECT_LENGTH)
        service = request[0]
        handler = {
            0x10: self._session_control,
            0x22: self._read_did,
            0x2E: self._write_did,
            0x2F: self._io_control,
            0x31: self._routine_control,
            0x3E: self._tester_present,
        }.get(service)
        if handler is None:
            return self._negative(service, NRC_SERVICE_NOT_SUPPORTED)
        return handler(request)

    # -- services --------------------------------------------------------
    def _session_control(self, req):
        if len(req) != 2:
            return self._negative(0x10, NRC_INCORRECT_LENGTH)
        if req[1] not in (0x01, 0x03):
            return self._negative(0x10, NRC_SUBFUNCTION_NOT_SUPPORTED)
        self.session = req[1]
        if self.session == 0x01:          # back to default: release all forced outputs
            self.forced.clear()
        return bytes([0x50, req[1], 0x00, 0x32, 0x01, 0xF4])

    def _tester_present(self, req):
        if len(req) != 2 or req[1] != 0x00:
            return self._negative(0x3E, NRC_SUBFUNCTION_NOT_SUPPORTED)
        return bytes([0x7E, 0x00])

    def _read_did(self, req):
        if len(req) != 3:
            return self._negative(0x22, NRC_INCORRECT_LENGTH)
        did = (req[1] << 8) | req[2]
        if did in LAMP_STATE_DID:
            data = bytes([self._effective(LAMP_STATE_DID[did])])
        elif did == DID_SW_VERSION:
            data = b"SIM-1.0.0"
        elif did == DID_DRL_LEVEL:
            data = bytes([self.drl_level])
        else:
            return self._negative(0x22, NRC_REQUEST_OUT_OF_RANGE)
        return bytes([0x62, req[1], req[2]]) + data

    def _write_did(self, req):
        blocked = self._needs_extended(0x2E)
        if blocked:
            return blocked
        if len(req) < 4:
            return self._negative(0x2E, NRC_INCORRECT_LENGTH)
        did = (req[1] << 8) | req[2]
        if did != DID_DRL_LEVEL:
            return self._negative(0x2E, NRC_REQUEST_OUT_OF_RANGE)
        if len(req) != 4:
            return self._negative(0x2E, NRC_INCORRECT_LENGTH)
        if req[3] > 100:
            return self._negative(0x2E, NRC_REQUEST_OUT_OF_RANGE)
        self.drl_level = req[3]
        return bytes([0x6E, req[1], req[2]])

    def _io_control(self, req):
        blocked = self._needs_extended(0x2F)
        if blocked:
            return blocked
        if len(req) < 4:
            return self._negative(0x2F, NRC_INCORRECT_LENGTH)
        did = (req[1] << 8) | req[2]
        option = req[3]
        if did not in LAMP_IO_DID:
            return self._negative(0x2F, NRC_REQUEST_OUT_OF_RANGE)
        lamp = LAMP_IO_DID[did]
        if option == 0x00:                                   # return control to ECU
            self.forced.pop(lamp, None)
            return bytes([0x6F, req[1], req[2], 0x00])
        if option == 0x03:                                   # short term adjustment
            if len(req) != 5:
                return self._negative(0x2F, NRC_INCORRECT_LENGTH)
            if req[4] not in (0, 1):
                return self._negative(0x2F, NRC_REQUEST_OUT_OF_RANGE)
            self.forced[lamp] = req[4]
            return bytes([0x6F, req[1], req[2], 0x03, req[4]])
        return self._negative(0x2F, NRC_REQUEST_OUT_OF_RANGE)

    def _routine_control(self, req):
        blocked = self._needs_extended(0x31)
        if blocked:
            return blocked
        if len(req) < 4:
            return self._negative(0x31, NRC_INCORRECT_LENGTH)
        sub, rid = req[1], (req[2] << 8) | req[3]
        if sub not in (0x01, 0x02, 0x03):
            return self._negative(0x31, NRC_SUBFUNCTION_NOT_SUPPORTED)
        if rid != ROUTINE_LAMP_SELF_TEST:
            return self._negative(0x31, NRC_REQUEST_OUT_OF_RANGE)
        if sub == 0x01:
            if self.forced:                      # cannot self-test while outputs are forced
                return self._negative(0x31, NRC_CONDITIONS_NOT_CORRECT)
            self.self_test_result = 0x00         # 0x00 = all lamp circuits OK
            return bytes([0x71, 0x01, req[2], req[3], self.self_test_result])
        if sub == 0x02:
            return bytes([0x71, 0x02, req[2], req[3]])
        if self.self_test_result is None:
            return self._negative(0x31, NRC_CONDITIONS_NOT_CORRECT)
        return bytes([0x71, 0x03, req[2], req[3], self.self_test_result])
