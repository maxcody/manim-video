from manim import *

# ── palette ────────────────────────────────────────────────────────────────────
OSMIUM_BLUE   = "#4B8BBE"
OSMIUM_GREEN  = "#2ECC71"
OSMIUM_RED    = "#E74C3C"
OSMIUM_YELLOW = "#F1C40F"
OSMIUM_PURPLE = "#9B59B6"
OSMIUM_GREY   = "#95A5A6"
OSMIUM_DARK   = "#34495E"
BG            = "#0D0D0D"

MONO = "Courier"


def make_box(text, color=WHITE, width=3.2, height=0.8, font_size=28, fill=BG):
    rect = RoundedRectangle(
        corner_radius=0.15,
        width=width,
        height=height,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=fill,
        fill_opacity=1,
    )
    lbl = Text(text, font_size=font_size, color=color)
    lbl.move_to(rect)
    return VGroup(rect, lbl)


def code_block(lines, font_size=22, line_pitch=0.42):
    """lines: list of (text, color). Returns a VGroup of Text lines positioned at a
    fixed vertical pitch and a common left edge — immune to blank lines and varying
    glyph heights (which break VGroup.arrange)."""
    # monospace character width at this font size (for explicit indentation)
    ruler = Text("X" * 20, font=MONO, font_size=font_size)
    char_w = ruler.get_width() / 20

    mobs = VGroup()
    indents = []
    for text, color in lines:
        if text:
            stripped = text.lstrip(" ")
            indents.append(len(text) - len(stripped))
            mobs.add(Text(stripped, font=MONO, font_size=font_size, color=color))
        else:
            indents.append(0)
            mobs.add(Text(".", font=MONO, font_size=font_size, color=color).set_opacity(0))

    # flush every visible glyph-run to a common left edge, then shift by indent
    left_x = min(m.get_left()[0] for m in mobs)
    for i, m in enumerate(mobs):
        m.align_to([left_x, 0, 0], LEFT)
        m.shift(RIGHT * indents[i] * char_w)
        m.set_y(-i * line_pitch)
    mobs.move_to(ORIGIN)
    return mobs


def section_header(s, label, idx, total):
    """Animate a numbered section header; returns the mobjects to clean up."""
    chip = Text(f"{idx}/{total}", font_size=22, color=OSMIUM_GREY)
    title = Text(label, font_size=42, color=WHITE)
    header = VGroup(title, chip).arrange(RIGHT, buff=0.4)
    header.to_edge(UP, buff=0.55)
    underline = Line(
        header.get_left() + DOWN * 0.35,
        header.get_right() + DOWN * 0.35,
        color=OSMIUM_BLUE, stroke_width=2,
    )
    s.play(Write(title), FadeIn(chip), Create(underline), run_time=0.9)
    return VGroup(header, underline)


# ── 0 ── Title ─────────────────────────────────────────────────────────────────
class TitleScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        title = Text("Osmium", font_size=92, color=WHITE)
        sub = Text("A Technical Deep Dive", font_size=40, color=OSMIUM_BLUE)
        sub.next_to(title, DOWN, buff=0.3)
        tag = Text(
            "The deterministic firewall between an agent and its tools",
            font_size=26, color=OSMIUM_GREY,
        )
        tag.next_to(sub, DOWN, buff=0.45)

        s.play(Write(title, run_time=1.2))
        s.play(FadeIn(sub, shift=UP * 0.2))
        s.play(FadeIn(tag, shift=UP * 0.15))
        s.wait(2)

        thesis = Text(
            "Not an LLM safety layer.\nA YAML rule list evaluated in pure code.",
            font_size=30, color=WHITE, line_spacing=1.2,
        )
        thesis.next_to(tag, DOWN, buff=0.7)
        s.play(FadeIn(thesis, shift=UP * 0.2))
        s.wait(2.5)
        s.play(FadeOut(VGroup(title, sub, tag, thesis)))


# ── 1 ── Three layers ───────────────────────────────────────────────────────────
class LayersScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "Architecture", 1, 7)

        # three stacked layers
        facade = make_box("Facade   —   govern.py",
                          color=OSMIUM_PURPLE, width=9.5, height=0.95, font_size=26)
        adapters = make_box("Adapters   —   langchain · openai · claude · openai_chat",
                            color=OSMIUM_BLUE, width=9.5, height=0.95, font_size=24)
        kernel = make_box("Kernel   —   action · policy · matcher · governor · replay",
                          color=OSMIUM_GREEN, width=9.5, height=0.95, font_size=24)

        stack = VGroup(facade, adapters, kernel).arrange(DOWN, buff=0.55)
        stack.move_to(UP * 0.3)

        s.play(FadeIn(facade, shift=DOWN * 0.2))
        s.play(FadeIn(adapters, shift=DOWN * 0.2))
        s.play(FadeIn(kernel, shift=DOWN * 0.2))
        s.wait(0.4)

        # lazy-loading callout
        lazy = Text(
            "import osmium  →  pulls ONLY the kernel.\nLangChain / OpenAI / Claude adapters load on demand.",
            font_size=24, color=OSMIUM_YELLOW, line_spacing=1.2,
        )
        lazy.to_edge(DOWN, buff=0.6)
        s.play(FadeIn(lazy, shift=UP * 0.2))
        s.wait(2.5)
        s.play(FadeOut(VGroup(head, stack, lazy)))


# ── 2 ── Action envelope ─────────────────────────────────────────────────────────
class ActionScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "Step 1 — the Action envelope", 2, 7)

        intro = Text(
            "Every adapter normalizes its framework's tool call into one struct:",
            font_size=24, color=OSMIUM_GREY,
        )
        intro.next_to(head, DOWN, buff=0.4)

        lines = [
            ("Action(", WHITE),
            ('    kind="tool.call",', OSMIUM_BLUE),
            ('    target="read_file",          # tool name — matched vs policy', OSMIUM_GREEN),
            ("    operation=None,              # rarely used in MVP", OSMIUM_GREY),
            ('    args={"path": "demo/foo.md"},# shallow dict of arguments', OSMIUM_YELLOW),
            ('    metadata={"agent_id": "x"},  # audit only — NOT matched', OSMIUM_RED),
            (")", WHITE),
        ]
        code = code_block(lines, font_size=23)
        code.next_to(intro, DOWN, buff=0.45).to_edge(LEFT, buff=1.0)

        s.play(FadeIn(intro))
        s.play(LaggedStart(*[FadeIn(ln, shift=RIGHT * 0.1) for ln in code], lag_ratio=0.12))
        s.wait(0.5)

        # highlight metadata exclusion
        meta_rect = SurroundingRectangle(code[5], color=OSMIUM_RED, buff=0.06, corner_radius=0.05)
        meta_note = Text("attached for logging / replay,\nbut never used in rule matching",
                         font_size=20, color=OSMIUM_RED, line_spacing=1.1)
        meta_note.next_to(code, DOWN, buff=0.5)
        s.play(Create(meta_rect), FadeIn(meta_note))
        s.wait(1.8)

        fp = Text('fingerprint()  →  "tool.call:read_file(path)"',
                  font=MONO, font_size=24, color=WHITE)
        fp.next_to(meta_note, DOWN, buff=0.4)
        fp_note = Text("the audit-line identity of a call", font_size=20, color=OSMIUM_GREY)
        fp_note.next_to(fp, DOWN, buff=0.15)
        s.play(FadeOut(meta_rect, meta_note), FadeIn(fp), FadeIn(fp_note))
        s.wait(2)
        s.play(FadeOut(VGroup(head, intro, code, fp, fp_note)))


# ── 3 ── Policy + Matcher ────────────────────────────────────────────────────────
class MatcherScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "Step 2 — Policy & the glob Matcher", 3, 7)

        yaml_lines = [
            ("version: 1", WHITE),
            ("default: deny        # only 'deny' allowed (fail-closed)", OSMIUM_RED),
            ("", WHITE),
            ("allow:", WHITE),
            ("  - id: read-demo", OSMIUM_GREEN),
            ("    target: read_file", OSMIUM_GREEN),
            ("    args:", OSMIUM_GREEN),
            ('      path: { match: "demo/**" }', OSMIUM_GREEN),
            ("", WHITE),
            ("deny:", WHITE),
            ("  - id: never-env", OSMIUM_RED),
            ("    target: read_file", OSMIUM_RED),
            ("    args:", OSMIUM_RED),
            ('      path: { match: "**/.env" }', OSMIUM_RED),
        ]
        code = code_block(yaml_lines, font_size=21, line_pitch=0.40)
        code.to_edge(LEFT, buff=0.9).shift(DOWN * 0.3)

        s.play(LaggedStart(*[FadeIn(ln, shift=RIGHT * 0.08) for ln in code], lag_ratio=0.05))
        s.wait(0.4)

        # right column: matching rules
        rules_title = Text("args matching", font_size=26, color=OSMIUM_YELLOW)
        rules = VGroup(
            Text("• each rule key must EXIST in args", font_size=21, color=WHITE),
            Text("• value = exact eq  OR  { match: glob }", font_size=21, color=WHITE),
            Text("• unspecified args are ignored", font_size=21, color=WHITE),
            Text("  (rules are minimums, not schemas)", font_size=19, color=OSMIUM_GREY),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        rules_grp = VGroup(rules_title, rules).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        rules_grp.to_edge(RIGHT, buff=0.7).align_to(code, UP)

        s.play(FadeIn(rules_title), LaggedStart(*[FadeIn(r, shift=LEFT * 0.1) for r in rules], lag_ratio=0.15))
        s.wait(1.5)

        # glob matcher box
        glob_title = Text("glob matcher", font_size=26, color=OSMIUM_PURPLE)
        glob = VGroup(
            Text("fnmatch  +  ** recursive  (demo/**, **/.env)", font_size=20, color=WHITE),
            Text("patterns cached  ·  max 512 chars", font_size=20, color=WHITE),
            Text("max 8 ** segments   ←  ReDoS protection", font_size=20, color=OSMIUM_RED),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        glob_grp = VGroup(glob_title, glob).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        glob_grp.next_to(rules_grp, DOWN, buff=0.6).align_to(rules_grp, LEFT)

        s.play(FadeIn(glob_title), LaggedStart(*[FadeIn(g, shift=LEFT * 0.1) for g in glob], lag_ratio=0.15))
        s.wait(2.5)
        s.play(FadeOut(VGroup(head, code, rules_grp, glob_grp)))


# ── 4 ── Governor.evaluate ───────────────────────────────────────────────────────
class GovernorScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "Step 3 — Governor.evaluate()", 4, 7)

        # 4-step pipeline as vertical flow
        steps = [
            ("1.  validate action", "kind + target non-empty", OSMIUM_GREY,
             "INVALID_ACTION", OSMIUM_RED),
            ("2.  scan DENY rules", "document order · first match", OSMIUM_RED,
             "DENY_OVERRIDE", OSMIUM_RED),
            ("3.  scan ALLOW rules", "document order · first match", OSMIUM_GREEN,
             "ALLOW", OSMIUM_GREEN),
            ("4.  no match", "fail closed", OSMIUM_GREY,
             "DEFAULT_DENY", OSMIUM_RED),
        ]

        rows = VGroup()
        for main, detail, color, outcome, ocolor in steps:
            left = make_box(main, color=color, width=3.8, height=0.62, font_size=22)
            det = Text(detail, font_size=18, color=OSMIUM_GREY)
            det.next_to(left, RIGHT, buff=0.3)
            out = Text("→ " + outcome, font_size=20, color=ocolor, weight=BOLD)
            out.next_to(det, RIGHT, buff=0.4)
            row = VGroup(left, det, out)
            rows.add(row)
        rows.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        rows.next_to(head, DOWN, buff=0.35).to_edge(LEFT, buff=0.8)

        for row in rows:
            s.play(FadeIn(row[0], shift=RIGHT * 0.2), run_time=0.35)
            s.play(FadeIn(row[1]), FadeIn(row[2]), run_time=0.35)
        s.wait(1.0)

        # Decision object — pinned bottom-left, clear of the step rows
        dec_lines = [
            ("Decision(", WHITE),
            ("    allowed=False,", OSMIUM_RED),
            ('    reason="DENY_OVERRIDE",', OSMIUM_RED),
            ('    rule_id="never-env",', OSMIUM_YELLOW),
            ("    action=<the Action>,", OSMIUM_GREY),
            (")", WHITE),
        ]
        dec = code_block(dec_lines, font_size=18, line_pitch=0.33)
        dec_box = SurroundingRectangle(dec, color=OSMIUM_DARK, buff=0.2, corner_radius=0.1)
        dec_grp = VGroup(dec_box, dec)
        dec_grp.to_corner(DL, buff=0.7)

        listeners = Text(
            "on_decision(fn) fires after every eval.\nListener exceptions are SWALLOWED —\nenforcement never depends on logging.",
            font_size=21, color=OSMIUM_YELLOW, line_spacing=1.2,
        )
        listeners.next_to(dec_grp, RIGHT, buff=0.9).align_to(dec_grp, UP)

        s.play(FadeIn(dec_grp, shift=UP * 0.2))
        s.play(FadeIn(listeners, shift=UP * 0.2))
        s.wait(2.8)
        s.play(FadeOut(VGroup(head, rows, dec_grp, listeners)))


# ── 5 ── govern() facade ─────────────────────────────────────────────────────────
class GovernScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "govern() — attachment dispatch", 5, 7)

        call = Text(
            'govern(target, policy="policy.yaml", on_decision=trace, metadata={...})',
            font=MONO, font_size=22, color=WHITE,
        )
        if call.get_width() > 12.5:
            call.set_width(12.5)
        call.next_to(head, DOWN, buff=0.4)
        s.play(FadeIn(call))

        pre = VGroup(
            Text("1.  load Governor from path (or accept instance)", font_size=21, color=OSMIUM_GREY),
            Text("2.  register on_decision if provided", font_size=21, color=OSMIUM_GREY),
            Text("3.  REJECT CompiledStateGraph early", font_size=21, color=OSMIUM_RED),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        pre.next_to(call, DOWN, buff=0.4).to_edge(LEFT, buff=1.0)
        s.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.1) for p in pre], lag_ratio=0.15))
        s.wait(0.8)

        strat_title = Text("4.  try strategies in order until one binds:", font_size=22, color=WHITE)
        strat_title.next_to(pre, DOWN, buff=0.4).align_to(pre, LEFT)
        s.play(FadeIn(strat_title))

        strategies = [
            ("isinstance(target, list)", "append LangChainGovernanceMiddleware", OSMIUM_BLUE),
            ("tools all FunctionTool", "append guardrail to each tool", OSMIUM_GREEN),
            ("isinstance ClaudeAgentOptions", "append PreToolUse hook", OSMIUM_PURPLE),
            ("tools = list of callables", "replace each w/ governed wrapper", OSMIUM_YELLOW),
        ]
        rows = VGroup()
        for i, (cond, action, color) in enumerate(strategies, 1):
            num = Text(str(i), font_size=22, color=color, weight=BOLD)
            cond_m = Text(cond, font=MONO, font_size=19, color=color)
            arr = Text("→", font_size=20, color=OSMIUM_GREY)
            act = Text(action, font_size=19, color=WHITE)
            row = VGroup(num, cond_m, arr, act).arrange(RIGHT, buff=0.3)
            rows.add(row)
        rows.arrange(DOWN, buff=0.24, aligned_edge=LEFT)
        rows.next_to(strat_title, DOWN, buff=0.35).align_to(strat_title, LEFT).shift(RIGHT * 0.3)

        for row in rows:
            s.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.45)
        s.wait(1.0)

        ret = Text("returns the Governor instance  (attach replay loggers later)",
                   font_size=21, color=OSMIUM_GREY)
        ret.to_edge(DOWN, buff=0.5)
        s.play(FadeIn(ret))
        s.wait(2.2)
        s.play(FadeOut(VGroup(head, call, pre, strat_title, rows, ret)))


# ── 6 ── Adapters: what the agent sees on deny ──────────────────────────────────
class AdapterScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "Adapters — deny surfaces", 6, 7)

        cols = ["SDK", "deny format", "tool runs?"]
        data = [
            ("LangChain",     "ToolMessage  status=error",   "no"),
            ("OpenAI Agents", "guardrail reject_content",    "no"),
            ("Claude SDK",    "permissionDecision: deny",    "no"),
            ("Hermes wrap",   "raises GovernedError",        "no"),
            ("OpenAI Chat",   "role:tool BLOCKED message",   "no"),
            ("OpenClaw (TS)", "{ action: block }",           "no"),
        ]

        col_x = [-5.2, -1.6, 4.2]
        header_row = VGroup(*[
            Text(c, font_size=24, color=OSMIUM_YELLOW, weight=BOLD).move_to([x, 2.2, 0])
            for c, x in zip(cols, col_x)
        ])
        # left-align first two columns
        header_row[0].align_to([col_x[0], 0, 0], LEFT)
        header_row[1].align_to([col_x[1], 0, 0], LEFT)

        s.play(FadeIn(header_row))
        line = Line([-6.2, 1.85, 0], [6.2, 1.85, 0], color=OSMIUM_DARK, stroke_width=2)
        s.play(Create(line))

        rows = VGroup()
        for i, (sdk, fmt, runs) in enumerate(data):
            y = 1.4 - i * 0.55
            sdk_m = Text(sdk, font=MONO, font_size=21, color=WHITE).move_to([col_x[0], y, 0]).align_to([col_x[0], 0, 0], LEFT)
            fmt_m = Text(fmt, font=MONO, font_size=20, color=OSMIUM_GREEN).move_to([col_x[1], y, 0]).align_to([col_x[1], 0, 0], LEFT)
            runs_m = Text(runs, font=MONO, font_size=21, color=OSMIUM_RED).move_to([col_x[2], y, 0])
            rows.add(VGroup(sdk_m, fmt_m, runs_m))

        for row in rows:
            s.play(FadeIn(row, shift=RIGHT * 0.1), run_time=0.3)
        s.wait(1.2)

        unify = Text(
            'every surface emits the same string:  "BLOCKED by Osmium [reason] tool=X rule=Y"',
            font_size=22, color=WHITE,
        )
        unify.to_edge(DOWN, buff=0.55)
        ubox = SurroundingRectangle(unify, color=OSMIUM_BLUE, buff=0.2, corner_radius=0.1)
        s.play(FadeIn(unify), Create(ubox))
        s.wait(2.5)
        s.play(FadeOut(VGroup(head, header_row, line, rows, unify, ubox)))


# ── 7 ── Replay / audit ─────────────────────────────────────────────────────────
class ReplayScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        head = section_header(s, "Audit & policy iteration", 7, 7)

        lines = [
            ("from osmium.replay import JSONLDecisionLogger", OSMIUM_BLUE),
            ("", WHITE),
            ('logger = JSONLDecisionLogger("decisions.jsonl")', WHITE),
            ("governor.on_decision(logger)", OSMIUM_GREEN),
            ("", WHITE),
            ("# every Action + Decision captured to disk", OSMIUM_GREY),
            ("$ osmium replay decisions.jsonl \\", OSMIUM_YELLOW),
            ("      --against candidate_policy.yaml", OSMIUM_YELLOW),
        ]
        code = code_block(lines, font_size=23)
        code.next_to(head, DOWN, buff=0.5).to_edge(LEFT, buff=1.0)
        s.play(LaggedStart(*[FadeIn(ln, shift=RIGHT * 0.1) for ln in code], lag_ratio=0.1))
        s.wait(0.8)

        # two output chips
        newly_denied = make_box("newly_denied", color=OSMIUM_RED, width=3.6, height=0.8, font_size=24)
        newly_allowed = make_box("newly_allowed", color=OSMIUM_GREEN, width=3.6, height=0.8, font_size=24)
        chips = VGroup(newly_denied, newly_allowed).arrange(RIGHT, buff=0.8)
        chips.next_to(code, DOWN, buff=0.7)

        s.play(FadeIn(newly_denied, shift=UP * 0.1), FadeIn(newly_allowed, shift=UP * 0.1))
        note = Text(
            "Re-run captured traffic against a candidate policy OFFLINE.\nSee the blast radius before you ship a policy change.",
            font_size=23, color=OSMIUM_GREY, line_spacing=1.2,
        )
        note.to_edge(DOWN, buff=0.6)
        s.play(FadeIn(note, shift=UP * 0.2))
        s.wait(2.8)
        s.play(FadeOut(VGroup(head, code, chips, note)))


# ── Outro ────────────────────────────────────────────────────────────────────────
class TechOutroScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        self._run(self)

    @staticmethod
    def _run(s):
        title = Text("Osmium", font_size=64, color=WHITE).to_edge(UP, buff=0.9)

        pillars = VGroup(
            Text("deterministic", font_size=30, color=OSMIUM_GREEN),
            Text("fail-closed", font_size=30, color=OSMIUM_RED),
            Text("SDK-agnostic", font_size=30, color=OSMIUM_BLUE),
            Text("auditable", font_size=30, color=OSMIUM_YELLOW),
        ).arrange(RIGHT, buff=0.7)
        pillars.next_to(title, DOWN, buff=0.6)

        flow = Text(
            "Action  →  deny (first match)  →  allow (first match)  →  default deny",
            font=MONO, font_size=26, color=WHITE,
        )
        if flow.get_width() > 12.0:
            flow.set_width(12.0)
        flow.next_to(pillars, DOWN, buff=0.7)
        flowbox = SurroundingRectangle(flow, color=OSMIUM_DARK, buff=0.25, corner_radius=0.1)

        close = Text("One policy. Any agent framework.", font_size=32, color=OSMIUM_GREY)
        close.next_to(flowbox, DOWN, buff=0.8)

        s.play(Write(title))
        s.play(LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in pillars], lag_ratio=0.2))
        s.play(FadeIn(flow), Create(flowbox))
        s.play(FadeIn(close, shift=UP * 0.2))
        s.wait(3)
        s.play(FadeOut(VGroup(title, pillars, flow, flowbox, close)))


# ── Combined technical video ─────────────────────────────────────────────────────
# Render: manim -qh scenes/osmium_technical.py OsmiumTechnical
class OsmiumTechnical(Scene):
    def construct(self):
        self.camera.background_color = BG
        for section in [
            TitleScene._run,
            LayersScene._run,
            ActionScene._run,
            MatcherScene._run,
            GovernorScene._run,
            GovernScene._run,
            AdapterScene._run,
            ReplayScene._run,
            TechOutroScene._run,
        ]:
            section(self)
