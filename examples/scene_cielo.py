from manim import *
import numpy as np

config.frame_width, config.frame_height = 9, 16      # unità adatte al 9:16

COL = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]

def titolo(s, t):
    s.add(Text(t, font_size=58, weight=BOLD).to_edge(UP, buff=3.4))

class Domanda(Scene):
    def construct(self):
        titolo(self, "Perché è blu?")
        cielo = Circle(radius=2.8, color=BLUE, fill_opacity=0.9)
        self.play(GrowFromCenter(cielo), run_time=1.5)
        self.play(FadeIn(Text("?", font_size=200)), cielo.animate.scale(1.25), run_time=3)

class Luce(Scene):
    def construct(self):
        titolo(self, "Tanti colori")
        sole = Circle(radius=1.2, color=YELLOW, fill_opacity=1).shift(UP * 2.3)
        raggi = VGroup(*[Line(sole.get_bottom(), DOWN * 4 + RIGHT * (i - 2.5) * 1.3, color=c, stroke_width=18) for i, c in enumerate(COL)])
        self.play(GrowFromCenter(sole), run_time=1)
        self.play(LaggedStart(*[Create(r) for r in raggi], lag_ratio=0.25), run_time=3)
        self.play(sole.animate.scale(1.3), run_time=1)

class Molecole(Scene):
    def construct(self):
        titolo(self, "L'aria")
        rng = np.random.default_rng(2)
        punti = VGroup(*[Dot([rng.uniform(-3.5, 3.5), rng.uniform(-4, 2.8), 0], radius=0.16, color=WHITE) for _ in range(45)])
        self.play(FadeIn(punti), run_time=1)
        for _ in range(4):
            self.play(*[p.animate.shift([rng.uniform(-.6, .6), rng.uniform(-.6, .6), 0]) for p in punti], run_time=1)

class Diffusione(Scene):
    def construct(self):
        titolo(self, "Il blu rimbalza")
        m = Dot(ORIGIN, radius=0.6, color=WHITE)
        self.add(m)
        self.play(Create(Line(LEFT * 4 + UP * 3, ORIGIN, color=BLUE, stroke_width=20)), run_time=1)
        fuori = [Arrow(ORIGIN, 3.5 * np.array([np.cos(a), np.sin(a), 0]), color=BLUE, stroke_width=14, buff=0.6) for a in np.linspace(0, TAU, 9)[:-1]]
        self.play(LaggedStart(*[GrowArrow(f) for f in fuori], lag_ratio=0.15), run_time=2.5)
        self.play(Rotate(VGroup(*fuori), PI / 6, about_point=ORIGIN), run_time=2)

class Rosso(Scene):
    def construct(self):
        titolo(self, "Il rosso passa")
        punti = VGroup(*[Dot([x, y, 0], radius=0.14) for x in (-2, 0, 2) for y in (-2, 0, 2)])
        self.add(punti)
        linea = Line(LEFT * 4 + DOWN, RIGHT * 4 + DOWN, color=RED, stroke_width=22)
        self.play(Create(linea), run_time=2.5)
        self.play(linea.animate.shift(UP * 2), punti.animate.scale(1.3), run_time=2.5)

class Occhi(Scene):
    def construct(self):
        titolo(self, "Ai nostri occhi")
        occhio = Ellipse(width=6.5, height=3.5, color=WHITE, stroke_width=10)
        iride = Circle(radius=1.4, color=BLUE, fill_opacity=1)
        self.play(Create(occhio), GrowFromCenter(iride), run_time=1.5)
        onde = VGroup(*[Circle(radius=2 + i * 0.7, color=BLUE, stroke_width=8) for i in range(3)])
        self.play(LaggedStart(*[Create(o) for o in onde], lag_ratio=0.3), run_time=2.5)
        self.play(VGroup(occhio, iride, onde).animate.scale(0.85), run_time=1.5)
