# Seismograph for Tildagon Badge
# Author: webboggles (weborder.uk)
# Licence: CC-BY-NC-4.0
# Source: https://github.com/webboggles/tildagon-seismograph

import app
import imu
import math
import os
import sys

from events.input import Buttons, BUTTON_TYPES

if sys.implementation.name == "micropython":
    _apps = os.listdir("/apps")
    _path = "/apps/seismograph"
    for _a in _apps:
        if "seismograph" in _a.lower():
            _path = "/apps/" + _a
            break
    ASSET_PATH = _path + "/"
else:
    ASSET_PATH = "apps/seismograph/"

BUFFER_SIZE = 100
MODES = ["X", "Y", "Z", "MAG"]
COLORS = {
    "X": (1.0, 0.3, 0.3),
    "Y": (0.3, 1.0, 0.3),
    "Z": (0.3, 0.6, 1.0),
    "MAG": (1.0, 1.0, 0.3),
}

PLOT_L = -95
PLOT_R = 95
PLOT_T = -42
PLOT_B = 48
PLOT_W = PLOT_R - PLOT_L
PLOT_H = PLOT_B - PLOT_T

_G = 0.2
SHAPE_VERTS = [
    (-1, -1, -1), (1, -1, -1), (1, -_G, -1), (-1, -_G, -1),
    (-1, -1, 1), (1, -1, 1), (1, -_G, 1), (-1, -_G, 1),
    (-1, _G, -1), (1, _G, -1), (1, 1, -1), (-1, 1, -1),
    (-1, _G, 1), (1, _G, 1), (1, 1, 1), (-1, 1, 1),
]
SHAPE_EDGES = [
    (0, 1), (1, 2), (2, 3), (3, 0),
    (4, 5), (5, 6), (6, 7), (7, 4),
    (0, 4), (1, 5), (2, 6), (3, 7),
    (8, 9), (9, 10), (10, 11), (11, 8),
    (12, 13), (13, 14), (14, 15), (15, 12),
    (8, 12), (9, 13), (10, 14), (11, 15),
]
SHAPE_TILT = 0.35
SHAPE_CT = math.cos(SHAPE_TILT)
SHAPE_ST = math.sin(SHAPE_TILT)
SHAPE_SIZE = 11
SHAPE_Y = -90

LOGO_W = 240
LOGO_H = 134


def _proj(vx, vy, vz, ca, sa):
    rx = (vx * ca + vz * sa) * SHAPE_SIZE
    rz = -vx * sa + vz * ca
    ry = (vy * SHAPE_CT - rz * SHAPE_ST) * SHAPE_SIZE
    return (rx, SHAPE_Y + ry)


class SeismographApp(app.App):
    MIN_SCALE = 0.05
    SCALE_MARGIN = 1.3
    SCALE_SMOOTH = 0.15

    def __init__(self):
        self.button_states = Buttons(self)
        self.mode_idx = 2
        self.buffer = []
        self.scale = 0.5
        self.baseline = 0.0
        self.peak = 0.0
        self.peak_timer = 0
        self.angle = 0.0
        self.show_credits = False
        self.tilt_x = 0.0
        self.tilt_y = 0.0

    def _read_value(self, acc):
        m = MODES[self.mode_idx]
        if m == "MAG":
            return math.sqrt(acc[0] ** 2 + acc[1] ** 2 + acc[2] ** 2)
        return acc["XYZ".index(m)]

    def update(self, delta):
        self.angle += delta * 0.001

        NUM_VIEWS = len(MODES) + 1

        if self.button_states.get(BUTTON_TYPES["CANCEL"]):
            self.button_states.clear()
            if self.show_credits:
                self.show_credits = False
                self.mode_idx = len(MODES) - 1
            else:
                self.minimise()
            return

        if self.button_states.get(BUTTON_TYPES["UP"]):
            self.button_states.clear()
            idx = (len(MODES) if self.show_credits else self.mode_idx) + 1
            idx = idx % NUM_VIEWS
            if idx == len(MODES):
                self.show_credits = True
            else:
                self.show_credits = False
                self.mode_idx = idx
                self.buffer = []
                self.peak = 0.0

        if self.button_states.get(BUTTON_TYPES["DOWN"]):
            self.button_states.clear()
            idx = (len(MODES) if self.show_credits else self.mode_idx) - 1
            idx = idx % NUM_VIEWS
            if idx == len(MODES):
                self.show_credits = True
            else:
                self.show_credits = False
                self.mode_idx = idx
                self.buffer = []
                self.peak = 0.0

        if self.button_states.get(BUTTON_TYPES["CONFIRM"]):
            self.button_states.clear()
            self.show_credits = True

        if self.show_credits:
            try:
                acc = imu.acc_read()
                self.tilt_x += (acc[1] * 1.5 - self.tilt_x) * 0.15
                self.tilt_y += (acc[0] * 1.5 - self.tilt_y) * 0.15
            except:
                pass
            return

        try:
            acc = imu.acc_read()
            val = self._read_value(acc)
            self.buffer.append(val)
            if len(self.buffer) > BUFFER_SIZE:
                self.buffer.pop(0)

            if self.buffer:
                self.baseline = sum(self.buffer) / len(self.buffer)

            max_dev = self.MIN_SCALE
            for v in self.buffer:
                d = abs(v - self.baseline)
                if d > max_dev:
                    max_dev = d
            target = max_dev * self.SCALE_MARGIN
            self.scale += (target - self.scale) * self.SCALE_SMOOTH

            dev = abs(val - self.baseline)
            if dev > self.peak:
                self.peak = dev
                self.peak_timer = 0
            else:
                self.peak_timer += 1
                if self.peak_timer > 60:
                    self.peak *= 0.97
        except:
            pass

    def _draw_credits(self, ctx):
        ctx.save()
        ctx.rgb(0.01, 0.02, 0.04).rectangle(-120, -120, 240, 240).fill()

        tx = self.tilt_x
        ty = self.tilt_y

        lx = -LOGO_W / 2 + tx * 1.0
        ly = -LOGO_H / 2 - 10 + ty * 1.0
        ctx.image(ASSET_PATH + "logo.png", lx, ly, LOGO_W, LOGO_H)

        ctx.font_size = 12
        u = "weborder.uk"
        uw = ctx.text_width(u)
        ctx.rgb(0.0, 0.83, 1.0).move_to(-uw / 2 + tx * 0.3, 90 + ty * 0.3).text(u)

        ctx.restore()

    def draw(self, ctx):
        if self.show_credits:
            self._draw_credits(ctx)
            return

        ctx.save()

        ctx.rgb(0.01, 0.02, 0.04).rectangle(-120, -120, 240, 240).fill()

        mode = MODES[self.mode_idx]
        r, g, b = COLORS[mode]

        ctx.line_width = 0.5
        ctx.rgb(0.08, 0.12, 0.08)
        for yo in [PLOT_T, 0, PLOT_B]:
            ctx.begin_path()
            ctx.move_to(PLOT_L, yo)
            ctx.line_to(PLOT_R, yo)
            ctx.stroke()

        step = PLOT_W // 4
        for i in range(5):
            x = PLOT_L + i * step
            ctx.begin_path()
            ctx.move_to(x, PLOT_T)
            ctx.line_to(x, PLOT_B)
            ctx.stroke()

        n = len(self.buffer)
        if n > 1:
            half_h = PLOT_H / 2.0
            ctx.line_width = 2
            ctx.rgb(r, g, b)
            ctx.begin_path()

            for i in range(n):
                x = PLOT_L + (i * PLOT_W) / (BUFFER_SIZE - 1)
                dev = self.buffer[i] - self.baseline
                y = -(dev / self.scale) * half_h
                if y < PLOT_T:
                    y = PLOT_T
                elif y > PLOT_B:
                    y = PLOT_B

                if i == 0:
                    ctx.move_to(x, y)
                else:
                    ctx.line_to(x, y)

            ctx.stroke()

        ca = math.cos(self.angle)
        sa = math.sin(self.angle)
        ctx.line_width = 1.5
        ctx.rgb(0.0, 0.83, 1.0)
        for a, b in SHAPE_EDGES:
            ax, ay = _proj(*SHAPE_VERTS[a], ca, sa)
            bx, by = _proj(*SHAPE_VERTS[b], ca, sa)
            ctx.begin_path()
            ctx.move_to(ax, ay)
            ctx.line_to(bx, by)
            ctx.stroke()

        ctx.font_size = 16
        title = "SEISMOGRAPH"
        tw = ctx.text_width(title)
        ctx.rgb(0.6, 0.8, 0.6).move_to(-tw / 2, -60).text(title)

        ctx.font_size = 13
        label = mode if mode == "MAG" else mode + " axis"
        lw = ctx.text_width(label)
        ctx.rgb(r, g, b).move_to(-lw / 2, -47).text(label)

        if n > 0:
            ctx.font_size = 11
            val_str = "{:.2f} m/s2".format(self.buffer[-1])
            vw = ctx.text_width(val_str)
            ctx.rgb(0.5, 0.5, 0.5).move_to(-vw / 2, 64).text(val_str)

            if self.peak > 0.0001:
                rm = max(0.0, min(9.9, 3 + math.log10(self.peak) * 2))
            else:
                rm = 0.0
            ctx.font_size = 14
            rs = "R{:.1f}".format(rm)
            rw = ctx.text_width(rs)
            if rm < 2:
                ctx.rgb(0.3, 0.7, 0.3)
            elif rm < 5:
                ctx.rgb(0.9, 0.7, 0.1)
            else:
                ctx.rgb(1.0, 0.2, 0.2)
            ctx.move_to(-rw / 2, 80).text(rs)

            ctx.font_size = 9
            peak_str = "peak {:.3f}".format(self.peak)
            pw = ctx.text_width(peak_str)
            ctx.rgb(0.4, 0.4, 0.4).move_to(-pw / 2, 92).text(peak_str)

        ctx.font_size = 9
        scale_str = "+/-{:.2f}".format(self.scale)
        ctx.rgb(0.3, 0.3, 0.3).move_to(PLOT_L, PLOT_T - 4).text(scale_str)

        ctx.rgb(0.25, 0.25, 0.25)
        ctx.begin_path()
        ctx.move_to(-5, 100)
        ctx.line_to(5, 100)
        ctx.line_to(0, 106)
        ctx.fill()

        ctx.restore()


__app_export__ = SeismographApp
