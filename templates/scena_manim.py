from manim import *

class Scena(Scene):
    def construct(self):
        q = Square(side_length=3, color=BLUE, fill_opacity=0.8)
        self.play(Create(q), run_time=1)
        self.play(Transform(q, Circle(radius=2, color=YELLOW, fill_opacity=0.8)), run_time=1.5)
        self.play(q.animate.shift(UP * 2), run_time=1)
