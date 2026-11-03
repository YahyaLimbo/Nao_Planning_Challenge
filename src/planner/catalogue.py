from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE_PATH = ROOT / "choreography" / "positions.json"
TRANSITIONS_PATH = ROOT / "choreography" / "transitions.json"
MAX_SIDE_DEG = 90

@dataclass(frozen=True)
class Position:
    name: str
    kind: str
    duration_s: float
    start_posture: str
    end_posture: str
    intermediate: bool = False
    turn_deg: int = 0
    script: str | None = None
    animation: str | None = None
    crg: str | None = None
    note: str | None = None

    @property
    def runnable(self) -> bool:
        return self.kind in {"posture", "motion", "animation"}


@dataclass
class Catalogue:
    positions: dict[str, Position]
    initial: str
    goal: str
    mandatory: list[str]
    min_intermediate: int
    max_duration_s: float
    mandatory_order_matters: bool = False
    transitions: dict[str, dict[str, float]] = field(default_factory=dict)
    _raw: dict = field(repr=False, default_factory=dict)

    @classmethod
    def load(cls, path: Path | str = CATALOGUE_PATH,
             transitions_path: Path | str = TRANSITIONS_PATH) -> "Catalogue":
        raw = json.loads(Path(path).read_text())
        tpath = Path(transitions_path)
        transitions = json.loads(tpath.read_text()) if tpath.exists() else {}
        positions = {
            name: Position(
                name=name,
                kind=spec.get("kind", "motion"),
                duration_s=float(spec.get("duration_s", 0)),
                start_posture=spec.get("start_posture", "any"),
                end_posture=spec.get("end_posture", "any"),
                intermediate=bool(spec.get("intermediate", False)),
                turn_deg=int(spec.get("turn_deg", 0)),
                script=spec.get("script"),
                animation=spec.get("animation"),
                crg=spec.get("crg"),
                note=spec.get("note"),
            )
            for name, spec in raw["positions"].items()
        }
        return cls(
            positions=positions,
            initial=raw["initial_position"],
            goal=raw["goal_position"],
            mandatory=list(raw["mandatory_positions"]),
            min_intermediate=int(raw["min_intermediate_positions"]),
            max_duration_s=float(raw["max_total_duration_s"]),
            mandatory_order_matters=bool(raw.get("mandatory_order_matters", False)),
            transitions=transitions,
            _raw=raw,
        )

    @property
    def intermediates(self) -> list[Position]:
        return [p for p in self.positions.values() if p.intermediate]

    def cost(self, a: str | None, b: str) -> float:
        if b not in self.positions:
            return 0.0
        if a is not None and a in self.positions:
            measured = self.transitions.get(a, {}).get(b)
            if measured is not None:
                return float(measured)
            posture = self.positions[a].end_posture
            same = [
                float(v[b])
                for k, v in self.transitions.items()
                if b in v and k in self.positions
                and self.positions[k].end_posture == posture
            ]
            if same:
                return min(same)
        return self.positions[b].duration_s

    def min_cost(self, b: str) -> float:
        if b not in self.positions:
            return 0.0
        seen = [v[b] for v in self.transitions.values() if b in v]
        seen.append(self.positions[b].duration_s)
        return min(float(v) for v in seen)

    def duration(self, sequence: list[str]) -> float:
        known = [n for n in sequence if n in self.positions]
        if not known:
            return 0.0
        total = self.cost(None, known[0])
        for a, b in zip(known, known[1:]):
            total += self.cost(a, b)
        return total

    def transition_ok(self, a: str, b: str) -> bool:
        end = self.positions[a].end_posture
        start = self.positions[b].start_posture
        return "any" in (end, start) or end == start

    def heading_of(self, used) -> int:
        return sum(self.positions[n].turn_deg for n in used)

    def heading_after(self, heading: int, name: str) -> int | None:
        spec = self.positions[name]
        new = heading + spec.turn_deg
        if abs(new) > MAX_SIDE_DEG:
            return None
        if not spec.intermediate and new != 0:
            return None
        return new

    def heading_errors(self, sequence: list[str]) -> list[str]:
        heading = 0
        for name in sequence:
            new = self.heading_after(heading, name)
            if new is None:
                turned = heading + self.positions[name].turn_deg
                if abs(turned) > MAX_SIDE_DEG:
                    return [f"{name} would turn the robot's back to the audience ({turned:+d} deg)"]
                return [f"{name} must face the audience, but the robot is turned {heading:+d} deg"]
            heading = new
        return []

    def check(self, sequence: list[str]) -> list[str]:
        errors: list[str] = []

        unknown = [n for n in sequence if n not in self.positions]
        if unknown:
            return [f"unknown position(s): {', '.join(unknown)}"]

        if not sequence or sequence[0] != self.initial:
            errors.append(f"must start from {self.initial}")
        if not sequence or sequence[-1] != self.goal:
            errors.append(f"must end in {self.goal}")

        missing = [m for m in self.mandatory if m not in sequence]
        if missing:
            errors.append(f"missing mandatory position(s): {', '.join(missing)}")

        if self.mandatory_order_matters:
            order = [sequence.index(m) for m in self.mandatory if m in sequence]
            if order != sorted(order):
                errors.append(
                    "mandatory positions are not in the order listed in "
                    "positions.json"
                )

        used = {n for n in sequence if self.positions[n].intermediate}
        if len(used) < self.min_intermediate:
            errors.append(
                f"only {len(used)} distinct intermediate position(s), "
                f"at least {self.min_intermediate} required"
            )

        for a, b in zip(sequence, sequence[1:]):
            if not self.transition_ok(a, b):
                errors.append(
                    f"illegal transition {a} ({self.positions[a].end_posture}) "
                    f"-> {b} (needs {self.positions[b].start_posture})"
                )

        errors += self.heading_errors(sequence)

        not_runnable = sorted({n for n in sequence if not self.positions[n].runnable})
        if not_runnable:
            errors.append(
                f"not replayable by the executor (Choregraphe-only): {', '.join(not_runnable)}"
            )

        total = self.duration(sequence)
        if total > self.max_duration_s:
            errors.append(f"too long: {total:.0f}s > {self.max_duration_s:.0f}s")

        return errors
