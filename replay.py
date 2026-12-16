"""Run from a clean CAREC main checkout with this file in a separate site folder.
python -m pytest tests/unit --junitxml=tests.xml && PYTHONPATH=. python /path/to/replay.py
"""
import json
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


def main():
    root = Path(__file__).resolve().parent
    report = ElementTree.parse("tests.xml").find("testsuite")
    assert report is not None and all(report.get(k) == "0" for k in ("errors","skipped","failures"))
    data = dict(revision=subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip(),
                date=report.get("timestamp")[:10],
                tests=[c.get("name") for c in report.findall("testcase")],
                progress=json.loads(Path("evaluation/status.json").read_text()),
                tasks=json.loads((root/"tasks.json").read_text()),
                runs={m:replay(m) for m in ("Obstacle stop","Sensor timeout","Emergency stop")})
    assert data["tests"] and data["runs"]["Obstacle stop"][36][2] == "OBSTACLE_STOP"
    assert data["runs"]["Sensor timeout"][28][2] == "SENSOR_STALE"
    assert data["runs"]["Emergency stop"][-1][2] == "ESTOP_LATCHED"
    (root/"data.js").write_text("const snapshot = "+json.dumps(data,separators=(",",":"))+";\n")


if __name__ == "__main__":
    main()
