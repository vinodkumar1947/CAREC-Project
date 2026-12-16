"""Build dashboard evidence from a passing reference suite and synthetic inputs."""
import json
import os
import subprocess
from pathlib import Path
from xml.etree import ElementTree

from autonomy_ws.carec_simulation import Command, SafetyInput, SafetySupervisor, WheelchairSim


def replay(mode):
    sim, supervisor = WheelchairSim(), SafetySupervisor()
    frames = []
    for tick in range(81):
        now = tick * 100
        x = round(sim.pose.x_m, 4)
        obstacle = mode == "Obstacle stop" and tick < 56
        stale = mode == "Sensor timeout" and 26 <= tick < 55
        emergency = mode == "Emergency stop" and 36 <= tick < 49
        state = SafetyInput(now, Command(0.5, 0, now), round(2.4-x, 4) if obstacle else 10,
                            2500 if stale else now, emergency_stop=emergency)
        out = supervisor.evaluate(state)
        frames.append([x, out.command.linear_mps, out.reason, obstacle, emergency, now-state.sensor_stamp_ms])
        sim.step(out.command, 0.1)
    return frames


def passing_cases(report):
    suite = ElementTree.parse(report).find("testsuite")
    if suite is None or any(suite.get(k) != "0" for k in ("errors", "skipped", "failures")):
        raise ValueError("Dashboard requires a passing suite without skips")
    names = [case.attrib["name"] for case in suite.findall("testcase")]
    if not names or len(names) != int(suite.attrib["tests"]):
        raise ValueError("Incomplete test report")
    return names, suite.attrib["timestamp"][:10]


def checked_replay(mode, reason, start, end):
    # The dashboard describes these stop intervals in tenths of a second.
    frames = replay(mode)
    for tick, (_, speed, actual, *_) in enumerate(frames):
        stopped = start <= tick < end
        if (actual, speed) != ((reason, 0) if stopped else ("OK", 0.5)):
            raise ValueError(f"Review dashboard text for {mode} at tick {tick}")
    return frames


def main():
    tests, date = passing_cases("tests.xml")
    data = {
        "revision": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "run": int(os.environ["GITHUB_RUN_ID"]),
        "date": date,
        "tests": tests,
        "runs": {
            "Obstacle stop": checked_replay("Obstacle stop", "OBSTACLE_STOP", 36, 56),
            "Sensor timeout": checked_replay("Sensor timeout", "SENSOR_STALE", 28, 55),
            "Emergency stop": checked_replay("Emergency stop", "ESTOP_LATCHED", 36, 81),
        },
    }
    Path("evidence.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
