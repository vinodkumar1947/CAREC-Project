import pytest

from autonomy_ws.carec_simulation import Command, SafetyInput, SafetySupervisor, WheelchairSim


def state(**changes):
    values = dict(
        now_ms=1_000,
        command=Command(0.4, 0.0, 1_000),
        nearest_obstacle_m=2.0,
        sensor_stamp_ms=1_000,
        localization_valid=True,
        emergency_stop=False,
    )
    values.update(changes)
    return SafetyInput(**values)


@pytest.mark.parametrize(
    ("fault", "reason"),
    [
        ({"command": Command(0.4, 0.0, 700)}, "COMMAND_STALE"),
        ({"sensor_stamp_ms": 700}, "SENSOR_STALE"),
        ({"localization_valid": False}, "LOCALIZATION_INVALID"),
        ({"nearest_obstacle_m": 0.4}, "OBSTACLE_STOP"),
    ],
)
def test_faults_deterministically_stop(fault, reason):
    output = SafetySupervisor().evaluate(state(**fault))
    assert not output.allowed
    assert output.reason == reason
    assert output.command.linear_mps == 0.0
    assert output.command.angular_rps == 0.0


def test_forward_stop_boundary():
    supervisor = SafetySupervisor()
    stopped = supervisor.evaluate(state(nearest_obstacle_m=0.60))
    assert not stopped.allowed
    assert stopped.reason == "OBSTACLE_STOP"
    assert stopped.command.linear_mps == 0.0
    clear = supervisor.evaluate(state(nearest_obstacle_m=0.601))
    assert clear.allowed
    assert clear.command.linear_mps == 0.4


def test_emergency_stop_latches_until_authorized_reset():
    supervisor = SafetySupervisor()
    assert supervisor.evaluate(state(emergency_stop=True)).reason == "ESTOP_LATCHED"
    assert not supervisor.reset_emergency_stop(physically_authorized=True)
    assert supervisor.evaluate(state(localization_valid=False)).reason == "ESTOP_LATCHED"
    assert not supervisor.reset_emergency_stop(physically_authorized=True)
    assert supervisor.evaluate(state()).reason == "ESTOP_LATCHED"
    assert not supervisor.reset_emergency_stop(physically_authorized=False)
    for invalid in ("false", 1, None):
        assert not supervisor.reset_emergency_stop(physically_authorized=invalid)
        assert supervisor.evaluate(state()).reason == "ESTOP_LATCHED"
    assert supervisor.reset_emergency_stop(physically_authorized=True)
    # A delayed first evaluation cannot resume a request made before reset.
    for stamp in (1000, 1050, 1100):
        result = supervisor.evaluate(state(now_ms=1100, command=Command(0.4, 0.1, stamp)))
        assert result.reason == "POST_RESET_WAIT"
        assert not result.allowed and result.command == Command(0, 0, 1100)
    fresh = state(now_ms=1101, command=Command(0.4, 0.1, 1101))
    assert supervisor.evaluate(fresh).allowed
    assert not supervisor.evaluate(state(now_ms=1102)).allowed


def test_commands_are_limited():
    output = SafetySupervisor().evaluate(state(command=Command(2.0, -3.0, 1_000)))
    assert output.allowed
    assert output.reason == "LIMIT_APPLIED"
    assert output.command.linear_mps == pytest.approx(0.6)
    assert output.command.angular_rps == pytest.approx(-1.0)


def test_reverse_motion_is_not_blocked_by_forward_obstacle():
    output = SafetySupervisor().evaluate(
        state(command=Command(-0.2, 0.0, 1_000), nearest_obstacle_m=0.2)
    )
    assert output.allowed


def test_simulation_is_repeatable():
    first, second = WheelchairSim(), WheelchairSim()
    command = Command(0.5, 0.2, 0)
    for _ in range(20):
        first.step(command, 0.05)
        second.step(command, 0.05)
    assert first.pose == second.pose


def test_simulator_rejects_invalid_timestep():
    with pytest.raises(ValueError):
        WheelchairSim().step(Command(0.0, 0.0, 0), 0.0)


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"command": Command(float("nan"), 0.0, 1000)}, "COMMAND_INVALID"),
        ({"command": Command(0.4, float("inf"), 1000)}, "COMMAND_INVALID"),
        ({"command": Command(0.4, 0.0, 1001)}, "COMMAND_INVALID"),
        ({"command": Command(0.4, 0.0, -1)}, "COMMAND_INVALID"),
        ({"sensor_stamp_ms": 1001}, "SENSOR_INVALID"),
        ({"nearest_obstacle_m": float("nan")}, "SENSOR_INVALID"),
        ({"nearest_obstacle_m": float("inf")}, "SENSOR_INVALID"),
        ({"nearest_obstacle_m": -0.1}, "SENSOR_INVALID"),
        ({"now_ms": -1}, "CLOCK_INVALID"),
    ],
)
def test_invalid_inputs_produce_zero_motion(changes, reason):
    output = SafetySupervisor().evaluate(state(**changes))
    assert not output.allowed
    assert output.reason == reason
    assert output.command.linear_mps == 0.0
    assert output.command.angular_rps == 0.0


def test_emergency_stop_remains_latched_with_invalid_input():
    supervisor = SafetySupervisor()
    output = supervisor.evaluate(state(now_ms=-1, emergency_stop=True))
    assert output.reason == "ESTOP_LATCHED"
    assert supervisor.evaluate(state()).reason == "ESTOP_LATCHED"


@pytest.mark.parametrize("changes, expected", [
    ({"command": None}, "COMMAND_INVALID"),
    ({"command": Command(True, 0, 1000)}, "COMMAND_INVALID"),
    ({"command": Command(0, None, 1000)}, "COMMAND_INVALID"),
    ({"nearest_obstacle_m": None}, "SENSOR_INVALID"),
    ({"nearest_obstacle_m": "3"}, "SENSOR_INVALID"),
    ({"localization_valid": "false"}, "LOCALIZATION_INVALID"),
    ({"emergency_stop": None}, "ESTOP_LATCHED"),
])
def test_malformed_input_stops(changes, expected):
    result = SafetySupervisor().evaluate(state(**changes))
    assert result.reason == expected
    assert not result.allowed and result.command == Command(0, 0, 1000)


def test_clock_rollback_rejects_even_consistent_stamps():
    supervisor = SafetySupervisor()
    assert supervisor.evaluate(state()).allowed
    for stamp in (900, 999):
        result = supervisor.evaluate(state(
            now_ms=stamp, command=Command(0.4, 0, stamp), sensor_stamp_ms=stamp))
        assert result.reason == "CLOCK_INVALID"
        assert not result.allowed and result.command == Command(0, 0, stamp)


@pytest.mark.parametrize("age", [250, 251])
def test_exact_timeout_boundaries(age):
    supervisor = SafetySupervisor()
    for update, reason in [
        ({"command": Command(0.4, 0, 1000 - age)}, "COMMAND_STALE"),
        ({"sensor_stamp_ms": 1000 - age}, "SENSOR_STALE"),
    ]:
        result = supervisor.evaluate(state(**update))
        if age == 250:
            assert result.allowed and result.reason == "OK"
        else:
            assert result.reason == reason
            assert not result.allowed and result.command == Command(0, 0, 1000)
