from manim import *

# ── palette ────────────────────────────────────────────────────────────────────
OSMIUM_BLUE   = "#4B8BBE"
OSMIUM_GREEN  = "#2ECC71"
OSMIUM_RED    = "#E74C3C"
OSMIUM_YELLOW = "#F1C40F"
OSMIUM_GREY   = "#95A5A6"
BG            = "#0D0D0D"


def make_box(text, color=WHITE, width=3.2, height=0.8, font_size=28):
    rect = RoundedRectangle(
        corner_radius=0.15,
        width=width,
        height=height,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=BG,
        fill_opacity=1,
    )
    lbl = Text(text, font_size=font_size, color=color)
    lbl.move_to(rect)
    return VGroup(rect, lbl)


# ── Individual scenes for development ─────────────────────────────────────────

class TitleScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        title = Text("Osmium", font_size=96, color=WHITE)
        line  = Line(LEFT * 3.5, RIGHT * 3.5, color=OSMIUM_BLUE, stroke_width=3)
        line.next_to(title, DOWN, buff=0.2)
        sub = Text(
            "A deterministic firewall for AI agent tool calls",
            font_size=30, color=OSMIUM_GREY,
        )
        sub.next_to(line, DOWN, buff=0.3)

        s.play(Write(title, run_time=1.2))
        s.play(Create(line))
        s.play(FadeIn(sub, shift=UP * 0.2))
        s.wait(2.5)
        s.play(FadeOut(VGroup(title, line, sub)))


class ProblemScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        agent = make_box("AI Agent", color=OSMIUM_BLUE, width=2.6)
        agent.shift(LEFT * 4)

        tools = VGroup(
            Text("read_file()", font_size=26, color=WHITE),
            Text("call_api()", font_size=26, color=WHITE),
            Text('bash("cmd")', font_size=26, color=OSMIUM_YELLOW),
            Text("delete_db()", font_size=26, color=OSMIUM_RED),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        tools.shift(RIGHT * 2.5)

        arrow = Arrow(agent.get_right(), tools.get_left(), buff=0.2, color=OSMIUM_GREY)

        question = Text(
            "The model decides what to call.\nWho decides if it's allowed?",
            font_size=30, color=WHITE,
        ).to_edge(DOWN, buff=0.8)

        s.play(FadeIn(agent, shift=RIGHT * 0.3))
        s.play(GrowArrow(arrow))
        s.play(LaggedStart(*[FadeIn(t, shift=LEFT * 0.15) for t in tools], lag_ratio=0.15))
        s.wait(0.4)

        danger_rect = SurroundingRectangle(
            tools[-1], color=OSMIUM_RED, corner_radius=0.1, buff=0.12,
        )
        s.play(Create(danger_rect))
        s.play(danger_rect.animate.set_stroke(opacity=0.25), run_time=0.45, rate_func=there_and_back)
        s.play(danger_rect.animate.set_stroke(opacity=0.25), run_time=0.45, rate_func=there_and_back)
        s.play(FadeIn(question, shift=UP * 0.2))
        s.wait(2)
        s.play(FadeOut(VGroup(agent, arrow, tools, danger_rect, question)))


class ArchitectureScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        header = Text("How Osmium Works", font_size=42, color=WHITE)
        header.to_edge(UP, buff=0.65)

        agent_box = make_box("Agent",           color=OSMIUM_BLUE,   width=2.4)
        gov_box   = make_box("Osmium\nGovernor", color=OSMIUM_YELLOW, width=2.8, height=1.2, font_size=26)
        tool_box  = make_box("Tool",            color=OSMIUM_GREEN,  width=2.4)

        agent_box.shift(LEFT * 4.5)
        tool_box.shift(RIGHT * 4.5)

        arrow_in = Arrow(agent_box.get_right(), gov_box.get_left(), buff=0.15, color=OSMIUM_GREY)
        lbl_in   = Text("tool call", font_size=22, color=OSMIUM_GREY)
        lbl_in.next_to(arrow_in, UP, buff=0.1)

        arrow_allow = Arrow(gov_box.get_right(), tool_box.get_left(), buff=0.15, color=OSMIUM_GREEN)
        lbl_allow   = Text("ALLOW → executes", font_size=22, color=OSMIUM_GREEN)
        lbl_allow.next_to(arrow_allow, UP, buff=0.1)

        deny_arrow = CurvedArrow(
            gov_box.get_bottom() + DOWN * 0.05,
            agent_box.get_bottom() + DOWN * 0.05,
            angle=TAU / 5,
            color=OSMIUM_RED,
        )
        lbl_deny = Text("DENY → blocked message", font_size=22, color=OSMIUM_RED)
        lbl_deny.next_to(deny_arrow, DOWN, buff=0.15)

        note = Text(
            "Tool body never runs on deny. Agent sees an error and continues.",
            font_size=24, color=OSMIUM_GREY,
        ).to_edge(DOWN, buff=0.55)

        s.play(Write(header))
        s.play(FadeIn(agent_box, shift=RIGHT * 0.3))
        s.play(GrowArrow(arrow_in), FadeIn(lbl_in))
        s.play(FadeIn(gov_box, scale=0.9))
        s.wait(0.3)
        s.play(GrowArrow(arrow_allow), FadeIn(lbl_allow))
        s.play(FadeIn(tool_box, shift=LEFT * 0.3))
        s.wait(0.3)
        s.play(Create(deny_arrow), FadeIn(lbl_deny))
        s.play(FadeIn(note, shift=UP * 0.15))
        s.wait(2.5)
        s.play(FadeOut(VGroup(
            header, agent_box, gov_box, tool_box,
            arrow_in, lbl_in, arrow_allow, lbl_allow,
            deny_arrow, lbl_deny, note,
        )))


POLICY_LINES = [
    ("default: deny",                        OSMIUM_RED),
    ("",                                     WHITE),
    ("allow:",                               WHITE),
    ("  - target: read_file",                OSMIUM_GREEN),
    ("    args:",                            OSMIUM_GREEN),
    ('      path: { match: "demo/**" }',     OSMIUM_GREEN),
    ("",                                     WHITE),
    ("deny:",                                WHITE),
    ("  - target: read_file",                OSMIUM_RED),
    ("    args:",                            OSMIUM_RED),
    ('      path: { match: "**/.env" }',     OSMIUM_RED),
]


class PolicyScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        header = Text("Policy as YAML", font_size=42, color=WHITE)
        header.to_edge(UP, buff=0.65)

        line_mobs = VGroup(*[
            Text(text if text else " ", font="Courier", font_size=25, color=color)
            for text, color in POLICY_LINES
        ]).arrange(DOWN, buff=0.19, aligned_edge=LEFT)
        line_mobs.center().shift(DOWN * 0.3 + LEFT * 0.5)

        s.play(Write(header))
        s.play(LaggedStart(*[FadeIn(ln, shift=RIGHT * 0.1) for ln in line_mobs], lag_ratio=0.07))
        s.wait(0.5)

        allow_rect = SurroundingRectangle(
            VGroup(*line_mobs[2:6]), color=OSMIUM_GREEN, corner_radius=0.1, buff=0.1,
        )
        allow_note = Text("allow list — glob paths", font_size=24, color=OSMIUM_GREEN)
        allow_note.next_to(allow_rect, RIGHT, buff=0.3)

        deny_rect = SurroundingRectangle(
            VGroup(*line_mobs[7:]), color=OSMIUM_RED, corner_radius=0.1, buff=0.1,
        )
        deny_note = Text("deny list — checked first", font_size=24, color=OSMIUM_RED)
        deny_note.next_to(deny_rect, RIGHT, buff=0.3)

        s.play(Create(allow_rect), FadeIn(allow_note))
        s.wait(1.3)
        s.play(ReplacementTransform(allow_rect, deny_rect), FadeOut(allow_note), FadeIn(deny_note))
        s.wait(1.8)
        s.play(FadeOut(VGroup(header, line_mobs, deny_rect, deny_note)))


DECISIONS = [
    (
        'read_file(path="secrets/.env")',
        "✗  BLOCKED",
        OSMIUM_RED,
        'hits deny rule: "**/.env"',
    ),
    (
        'read_file(path="demo/readme.md")',
        "✓  ALLOWED",
        OSMIUM_GREEN,
        'hits allow rule: "demo/**"',
    ),
    (
        'bash(cmd="rm -rf /")',
        "✗  BLOCKED  (default deny)",
        OSMIUM_RED,
        "no matching allow rule",
    ),
]


class DecisionScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        header = Text("Decision Flow", font_size=42, color=WHITE)
        header.to_edge(UP, buff=0.65)
        s.play(Write(header))

        for call_text, outcome, color, rule_text in DECISIONS:
            call_mob = Text(call_text, font="Courier", font_size=26, color=OSMIUM_YELLOW)
            call_mob.move_to(UP * 1.7)

            arrow_down = Arrow(call_mob.get_bottom(), UP * 0.5, buff=0.1, color=OSMIUM_GREY)

            gov = make_box("Governor", color=OSMIUM_GREY, width=2.8)
            gov.move_to(UP * 0.1)

            rule_mob = Text(rule_text, font_size=23, color=OSMIUM_GREY)
            rule_mob.next_to(gov, RIGHT, buff=0.4)

            result = Text(outcome, font_size=32, color=color, weight=BOLD)
            result.next_to(gov, DOWN, buff=0.55)

            s.play(FadeIn(call_mob, shift=DOWN * 0.2))
            s.play(GrowArrow(arrow_down))
            s.play(FadeIn(gov))
            s.play(FadeIn(rule_mob, shift=LEFT * 0.1))
            s.play(Write(result))
            s.wait(1.5)
            s.play(FadeOut(VGroup(call_mob, arrow_down, gov, rule_mob, result)))

        s.play(FadeOut(header))


class OutroScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        title = Text("Osmium", font_size=72, color=WHITE)
        title.to_edge(UP, buff=0.65)

        sdk_names = ["LangChain", "OpenAI Agents", "Claude SDK", "Hermes", "OpenAI Chat", "OpenClaw"]
        boxes = VGroup(*[
            make_box(name, color=OSMIUM_BLUE, width=2.9, height=0.72, font_size=24)
            for name in sdk_names
        ])
        row1 = VGroup(*boxes[:3]).arrange(RIGHT, buff=0.35)
        row2 = VGroup(*boxes[3:]).arrange(RIGHT, buff=0.35)
        VGroup(row1, row2).arrange(DOWN, buff=0.35).center().shift(DOWN * 0.2)

        tagline = Text("One policy. Any agent framework.", font_size=34, color=WHITE)
        tagline.to_edge(DOWN, buff=0.8)

        s.play(Write(title))
        s.play(LaggedStart(*[FadeIn(b, scale=0.85) for b in boxes], lag_ratio=0.1))
        s.play(FadeIn(tagline, shift=UP * 0.2))
        s.wait(3)
        s.play(FadeOut(VGroup(title, boxes, tagline)))


# ── Combined explainer ─────────────────────────────────────────────────────────
# Render: manim -pql scenes/osmium_explainer.py OsmiumExplainer

class OsmiumExplainer(Scene):
    def construct(self):
        self.camera.background_color = BG
        for section in [
            TitleScene._run,
            ProblemScene._run,
            ArchitectureScene._run,
            PolicyScene._run,
            DecisionScene._run,
            OutroScene._run,
        ]:
            section(self)
