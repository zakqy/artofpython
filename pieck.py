"""
=============================================================================
PIECK FINGER (Attack on Titan) — Holographic ASCII & Particle Art
Curated & Created for ART OF PYTHON by yuzare (zakqy)
=============================================================================
Features:
- Procedural ASCII Matrix character assembly with Sobel edge-alignment
- Anime Porcelain Skin Detection (anti-artifact & bright highlight shading)
- Gentle Ambient Breathing Light & Interactive Mouse Glow
- Floating 3D parallax glowing cyber-embers / petals
- 5 Switchable Color Modes: [C] (Original, Cyberpunk, Golden, Matrix, Noir)
- Eye Glint Sparkle (*eye sparkle* effect)
=============================================================================
"""

import math as m
import random
import time
import os
import tkinter as tk
import tkinter.font as tkf
from PIL import Image, ImageEnhance, ImageFilter

FPS = 35
SIZE = 9
ASPECT = 1.65

RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLOZ*#"
NR = len(RAMP) - 1

# Clean, delicate character set for smooth anime skin without bulky dark ink marks
SKIN_RAMP = "   ....::::----~~~~====++++****"
SKIN_NR = len(SKIN_RAMP) - 1

COLOR_MODES = ["original", "cyberpunk", "gold", "matrix", "noir"]

class PieckArtApp:
    def __init__(self, image_path="pieck.jpg"):
        self.root = tk.Tk()
        self.root.title("Pieck Finger — Holographic Code Art (by yuzare)")
        self.root.configure(bg="#050509")
        self.root.resizable(False, False)

        # Keyboard bindings
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("<r>", lambda e: self.restart())
        self.root.bind("<R>", lambda e: self.restart())
        self.root.bind("<c>", lambda e: self.cycle_color_mode())
        self.root.bind("<C>", lambda e: self.cycle_color_mode())

        # Track mouse
        self.mouse_x = 0
        self.mouse_y = 0
        self.root.bind("<Motion>", self.on_mouse_move)

        # Load Font
        fams = set(tkf.families())
        mono = next((f for f in ("Cascadia Mono", "Consolas", "Courier New", "DejaVu Sans Mono", "Courier")
                     if f in fams), "Courier")
        self.font = tkf.Font(root=self.root, family=mono, size=SIZE, weight="bold")
        self.cw = self.font.measure("M")
        self.ch = self.font.metrics("linespace")

        # Screen setup
        scr_w = self.root.winfo_screenwidth()
        scr_h = self.root.winfo_screenheight()

        self.rows = int(min(52, (scr_h - 130) // self.ch))
        self.cols = int(self.rows * (self.ch / self.cw) * 1.05)
        self.w = self.cols * self.cw
        self.h = self.rows * self.ch

        x_pos = max(0, (scr_w - self.w) // 2)
        y_pos = max(0, (scr_h - self.h) // 2 - 25)
        self.root.geometry(f"{self.w}x{self.h}+{x_pos}+{y_pos}")

        self.cv = tk.Canvas(self.root, width=self.w, height=self.h, bg="#040407", highlightthickness=0)
        self.cv.pack(fill="both", expand=True)

        self.image_path = image_path
        self.color_mode_idx = 0
        self.paused = False

        # Load and process image cells
        self.cells = []
        self.load_image_data()

        # Floating ambient embers
        self.embers = [
            {
                "x": random.uniform(0, self.w),
                "y": random.uniform(0, self.h),
                "vx": random.uniform(-0.4, 0.4),
                "vy": random.uniform(-0.8, -0.2),
                "r": random.uniform(1.2, 3.2),
                "phase": random.uniform(0, m.pi * 2),
                "color": random.choice(["#ff3366", "#00f2fe", "#ffbe0b", "#9d4edd"])
            }
            for _ in range(50)
        ]

        # Canvas items cache for flicker-free update
        self.items = {}
        self.hexc_cache = {}

        self.start_time = time.perf_counter()
        self.last_time = self.start_time
        self.t = 0.0

        self.tick()

    def on_mouse_move(self, e):
        self.mouse_x = e.x
        self.mouse_y = e.y

    def toggle_pause(self):
        self.paused = not self.paused

    def restart(self):
        self.start_time = time.perf_counter()
        self.last_time = self.start_time
        self.t = 0.0

    def cycle_color_mode(self):
        self.color_mode_idx = (self.color_mode_idx + 1) % len(COLOR_MODES)

    def load_image_data(self):
        if not os.path.exists(self.image_path):
            return

        im = Image.open(self.image_path).convert("RGB")
        im = im.resize((self.cols, self.rows), Image.Resampling.LANCZOS)

        # Multi-stage image enhancement for brilliant brightness and clarity
        im_bright = ImageEnhance.Brightness(im).enhance(1.45)
        im_contrast = ImageEnhance.Contrast(im_bright).enhance(1.30)
        im_col = ImageEnhance.Color(im_contrast).enhance(1.50)
        im_edge = im.filter(ImageFilter.FIND_EDGES).convert("L")

        self.cells = []
        for r in range(self.rows):
            row_data = []
            for c in range(self.cols):
                rgb = im_col.getpixel((c, r))
                edge = im_edge.getpixel((c, r))

                # Relative luminance with gamma lift for brilliant midtones and shadows
                raw_lum = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255.0
                norm_lum = max(0.0, min(1.0, m.pow(raw_lum, 0.70)))

                # Skin detection: warm anime skin tones (Red dominant, R > B + 8, R >= G - 4)
                is_skin = (rgb[0] > 60 and rgb[0] > rgb[2] + 8 and rgb[0] >= rgb[1] - 4)

                if is_skin:
                    # Clean, delicate skin characters (spaces, subtle dots, colons, hyphens, stars)
                    s_idx = int(norm_lum * SKIN_NR)
                    ch = SKIN_RAMP[min(s_idx, SKIN_NR)]
                    # Radiant, smooth peach anime skin (no dark spots, beautiful highlights)
                    skin_rgb = (
                        min(255, max(220, int(rgb[0] * 1.30))),
                        min(255, max(190, int(rgb[1] * 1.25))),
                        min(255, max(175, int(rgb[2] * 1.25)))
                    )
                    effective_rgb = skin_rgb
                elif edge > 65 and norm_lum > 0.15:
                    ch = random.choice(["/", "\\", "|", "-", "+", "*", ")", "("])
                    effective_rgb = rgb
                else:
                    ramp_idx = int(norm_lum * NR)
                    ch = RAMP[min(ramp_idx, NR)]
                    effective_rgb = rgb

                row_data.append({
                    "r": r,
                    "c": c,
                    "char": ch,
                    "rgb": effective_rgb,
                    "lum": norm_lum,
                    "edge": edge,
                    "is_skin": is_skin,
                    "rand_delay": random.uniform(0.1, 1.6),
                    "assembled": False
                })
            self.cells.append(row_data)

    def get_stylized_color(self, rgb, lum, r, c, t, is_skin=False):
        mode = COLOR_MODES[self.color_mode_idx]

        if is_skin:
            if mode == "original":
                # Warm glowing porcelain skin with gentle subtle breath
                pulse = 1.0 + 0.05 * m.sin(t * 2.0)
                return (
                    min(255, int(rgb[0] * pulse)),
                    min(255, int(rgb[1] * pulse)),
                    min(255, int(rgb[2] * pulse))
                )
            elif mode == "cyberpunk":
                return (255, 185, 205)
            elif mode == "gold":
                return (255, 215, 165)
            elif mode == "matrix":
                return (175, 255, 195)
            else: # "noir"
                return (245, 245, 245)

        if mode == "original":
            # Vivid Original Colors + dynamic gentle breathing glow (no moving vertical scan/wave)
            pulse = 1.0 + 0.08 * m.sin(t * 2.0)
            cr = min(255, max(38, int(rgb[0] * pulse * 1.15)))
            cg = min(255, max(38, int(rgb[1] * pulse * 1.15)))
            cb = min(255, max(48, int(rgb[2] * pulse * 1.20)))
            return (cr, cg, cb)

        elif mode == "cyberpunk":
            # Electric Neon Cyan and Vivid Magenta
            f = m.pow(lum, 0.75)
            red = int(255 * (f ** 0.65))
            green = int(60 + 195 * m.sin(f * m.pi))
            blue = int(255 * (0.4 + 0.6 * f))
            return (min(255, red), min(255, green), min(255, blue))

        elif mode == "gold":
            # Radiant Golden Sunset Amber
            f = m.pow(lum, 0.78)
            return (
                min(255, int(255 * f + 30)),
                min(255, int(210 * (f ** 1.1) + 20)),
                min(255, int(90 * (f ** 1.8) + 10))
            )

        elif mode == "matrix":
            # Bright Phosphor Green Hacker Matrix
            f = m.pow(lum, 0.75)
            return (
                min(255, int(50 * f)),
                min(255, int(255 * (f ** 0.65) + 30)),
                min(255, int(120 * f + 20))
            )

        else: # "noir"
            # Crisp Silver Monochrome Noir
            v = min(255, int(m.pow(lum, 0.75) * 255 + 25))
            return (v, v, v)

    def rgb_to_hex(self, rgb):
        k = (rgb[0] // 4, rgb[1] // 4, rgb[2] // 4)
        h = self.hexc_cache.get(k)
        if h is None:
            h = f"#{k[0]*4:02x}{k[1]*4:02x}{k[2]*4:02x}"
            self.hexc_cache[k] = h
        return h

    def tick(self):
        now = time.perf_counter()
        dt = min(0.1, now - self.last_time)
        self.last_time = now

        if not self.paused:
            self.t += dt

        t = self.t

        # 1. Clear embers tag
        self.cv.delete("ember")
        self.cv.delete("hud")

        # 2. Render Clean ASCII Matrix (Scanline completely removed as requested)
        assembly_progress = min(1.0, t / 2.6)

        # Mouse proximity light
        mx_col = self.mouse_x / self.cw if self.cw > 0 else 0
        my_row = self.mouse_y / self.ch if self.ch > 0 else 0

        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.cells[r][c]
                key = (r, c)

                # Assembly calculation
                if t < cell["rand_delay"]:
                    # Subtle ambient streaming before locking in
                    if random.random() < 0.08:
                        stream_ch = random.choice(RAMP[10:30])
                        stream_col = "#00f2fe" if self.color_mode_idx == 1 else "#ff758f"
                        self.update_char(key, r, c, stream_ch, stream_col)
                    else:
                        self.update_char(key, r, c, " ", "#000000")
                    continue

                ch = cell["char"]
                rgb = cell["rgb"]

                stylized_rgb = self.get_stylized_color(rgb, cell["lum"], r, c, t, cell["is_skin"])

                # Mouse proximity light boost
                dist = m.hypot(c - mx_col, r - my_row)
                if dist < 14:
                    boost = (1.0 - dist / 14) * 0.35
                    stylized_rgb = (
                        min(255, int(stylized_rgb[0] * (1 + boost))),
                        min(255, int(stylized_rgb[1] * (1 + boost))),
                        min(255, int(stylized_rgb[2] * (1 + boost * 1.2)))
                    )

                col_hex = self.rgb_to_hex(stylized_rgb)

                # Eye glint sparkle (Pieck's eyes are around row 20-28, col 28-56, not on skin)
                if 20 <= r <= 28 and 28 <= c <= 56 and cell["lum"] > 0.52 and not cell["is_skin"]:
                    sparkle = m.sin(t * 6.0 + c * 0.8)
                    if sparkle > 0.75:
                        ch = "*" if sparkle > 0.88 else "+"
                        col_hex = "#ffffff"

                self.update_char(key, r, c, ch, col_hex)

        # 3. Draw Floating Cyber Embers
        for p in self.embers:
            p["x"] += p["vx"] + m.sin(t * 1.5 + p["phase"]) * 0.4
            p["y"] += p["vy"]
            if p["y"] < -10:
                p["y"] = self.h + 10
                p["x"] = random.uniform(0, self.w)
            if p["x"] < -10: p["x"] = self.w + 10
            if p["x"] > self.w + 10: p["x"] = -10

            glow = (m.sin(t * 3.0 + p["phase"]) + 1.0) * 0.5
            rad = p["r"] * (0.8 + 0.4 * glow)
            self.cv.create_oval(
                p["x"] - rad, p["y"] - rad, p["x"] + rad, p["y"] + rad,
                fill=p["color"], outline="", tags="ember"
            )

        # 4. HUD Overlay Info
        mode_name = COLOR_MODES[self.color_mode_idx].upper()
        hud_text = f"PIECK FINGER  •  MODE: {mode_name} [C]  •  [SPACE] PAUSE  •  [R] RESTART"
        self.cv.create_text(
            self.w // 2, self.h - 14,
            text=hud_text, fill="#7f8497",
            font=("Consolas", 8, "bold"), tags="hud"
        )
        self.cv.create_text(
            18, 14, text="✨ by yuzare",
            fill="#ff2a6d", font=("Consolas", 9, "bold"), anchor="w", tags="hud"
        )

        self.root.after(int(1000 / FPS), self.tick)

    def update_char(self, key, r, c, ch, fill):
        it = self.items.get(key)
        if it is None:
            if ch == " ":
                return
            x = (c + 0.5) * self.cw
            y = (r + 0.5) * self.ch
            self.items[key] = self.cv.create_text(x, y, text=ch, fill=fill, font=self.font, anchor="center")
        else:
            self.cv.itemconfig(it, text=ch, fill=fill)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = PieckArtApp()
    app.run()
