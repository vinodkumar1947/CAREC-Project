"""Run from the repository root with python3 -m scripts.render_reference_demo.

Rendering only requires Pillow 10.1+ and Arial or DejaVu Sans. The chair is
schematic. The scenario supplies a synthetic range, not collision geometry.
"""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from autonomy_ws.carec_simulation import Command, SafetyInput, SafetySupervisor, WheelchairSim

OUTPUT = Path(__file__).resolve().parents[1] / "assets/readme/reference-demo.gif"
STEP_MS = 100
SCALE = 150  # pixels per metre along the travel axis
BARRIER = 2.2  # metres from the initial front marker
NAVY, PANEL, GRID = "#0b172b", "#12243c", "#203651"
WHITE, MUTED, MINT = "#f2f7ff", "#aec3dd", "#4fe1c2"
AMBER, CORAL = "#ffc460", "#ff8588"


def simulate():
    chair, supervisor = WheelchairSim(), SafetySupervisor()
    for tick in range(110):
        now = tick * STEP_MS
        # Sample position and command at the start of each interval.
        x = chair.pose.x_m
        barrier = tick < 52
        distance = round(BARRIER - x, 6) if barrier else 10.0
        pressed = 84 <= tick < 92
        request = Command(0.5, 0, now)
        result = supervisor.evaluate(SafetyInput(now, request, distance, now,
                                                emergency_stop=pressed))
        yield x, request, result, barrier, pressed
        chair.step(result.command, STEP_MS / 1000)


@lru_cache
def font(size, bold):
    for name in (("Arial Bold.ttf", "DejaVuSans-Bold.ttf") if bold
                 else ("Arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size * 2)
        except OSError:
            continue
    return ImageFont.load_default(size=size * 2)


def render(x, request, result, barrier, pressed):
    image = Image.new("RGB", (1920, 864), NAVY)
    draw = ImageDraw.Draw(image)

    def line(points, fill, width=2):
        draw.line([round(p * 2) for p in points], fill, width * 2, joint="curve")

    def box(left, top, right, bottom, fill, radius=0):
        draw.rounded_rectangle((2*left, 2*top, 2*right, 2*bottom), radius*2, fill)

    def circle(cx, cy, r, fill):
        draw.ellipse((2*(cx-r), 2*(cy-r), 2*(cx+r), 2*(cy+r)), fill)

    def label(px, py, text, size, fill=WHITE, bold=True, anchor="lm"):
        draw.text((2*px, 2*py), text, font=font(size, bold), fill=fill, anchor=anchor)

    title, color = {
        "OK": ("Moving forward" if barrier else "Path clear, motion resumes", MINT),
        "OBSTACLE_STOP": ("Obstacle detected, motion stops", AMBER),
        "ESTOP_LATCHED": ("Emergency stop pressed" if pressed
                          else "Button released, stop stays latched", CORAL),
    }[result.reason]
    label(36, 31, "CAREC   /   PYTHON REFERENCE SIMULATION", 16, MUTED)
    label(36, 72, title, 32)
    box(704, 39, 924, 82, color, 9)
    label(814, 61, result.reason, 18, NAVY, anchor="mm")

    box(0, 107, 960, 321, PANEL)
    for i in range(30, 960, 75):
        line((i, 108, i, 283), GRID, 1)
    for j in range(133, 284, 50):
        line((0, j, 960, j), GRID, 1)
    line((0, 284, 960, 284), MUTED)
    front = 220 + round(x * SCALE)
    line((220, 284, front, 284), MINT, 4)
    for m in range(5):
        px = 220 + m * SCALE
        line((px, 284, px, 290), MUTED)
        label(px, 305, f"{m} m", 15, MUTED, False, "mm")

    if barrier:
        wall = 220 + round(BARRIER * SCALE)
        box(wall, 165, wall+34, 283, AMBER, 3)
        for y in range(174, 275, 20):
            line((wall+3, y+6, wall+31, y-4), NAVY, 6)
        label(wall+52, 184, "Obstacle", 21, AMBER)
        line((front, 256, wall, 256), AMBER)
        label((front+wall)/2, 239, f"{BARRIER-x:.2f} m", 17, AMBER, True, "mm")

    # Side view. Wheel rotation follows the distance integrated by WheelchairSim.
    line((front-150, 148, front-130, 148, front-116, 215,
          front-50, 215, front-22, 258, front, 258), WHITE, 6)
    line((front-112, 248, front-70, 215, front-52, 266), MUTED, 6)
    line((front-117, 185, front-66, 185, front-66, 211), WHITE, 5)
    box(front-124, 179, front-56, 188, MINT, 4)
    box(front-123, 204, front-42, 219, MINT, 5)
    line((front-127, 144, front-115, 201), MINT, 14)
    box(front-106, 226, front-62, 250, MUTED, 5)
    for cx, r in [(front-115, 41), (front-52, 14)]:
        cy = 283-r
        circle(cx, cy, r, WHITE)
        circle(cx, cy, r-4, NAVY)
        for k in range(8):
            a = x*SCALE/r + k*pi/4
            line((cx, cy, cx+(r-5)*cos(a), cy+(r-5)*sin(a)), MUTED, 2)
        circle(cx, cy, r//4, MINT)
    circle(front, 257, 4, color)

    for px, name, value, tint in [
        (36, "REQUESTED SPEED", f"{request.linear_mps:.2f} m/s", WHITE),
        (354, "OUTPUT SPEED", f"{result.command.linear_mps:.2f} m/s", color),
        (674, "DISTANCE TRAVELED", f"{x:.2f} m", WHITE),
    ]:
        label(px, 352, name, 16, MUTED)
        label(px, 391, value, 31, tint)
    return image.resize((960, 432), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    frames = [render(*state).quantize(colors=128) for state in simulate()]
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:],
                   duration=STEP_MS, loop=0, disposal=1)
