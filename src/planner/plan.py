from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

from aima.search import Problem, astar_search

from planner.catalogue import ROOT, Catalogue

SKELETON = ["StandInit", "Sit", "SitRelax", "StandZero", "Stand", "Hello", "Wipe_Forehead", "Crouch"]

GAPS = {
    ("StandInit", "Sit"): (0, []),
    ("Sit", "SitRelax"): (0, []),
    ("SitRelax", "StandZero"): (0, []),
    ("StandZero", "Stand"): (0, []),
    ("Stand", "Hello"): (1, ["Rotation_foot_RLeg"]),
    ("Hello", "Wipe_Forehead"): (2, ["Robot_dance", "Macarena"]),
    ("Wipe_Forehead", "Crouch"): (4, ["Rotation_foot_LLeg", "Turn_back", "Rotation_handgun_object", "Bow"]),
}

AVOID = {"Move_backward", "Diagonal_left", "Diagonal_right", "Union_arms"}

CONNECTORS = {"StandInit"}


class GapProblem(Problem):
    def __init__(self, catalogue, start, goal, quota, required, forbidden):
        super().__init__((start, frozenset(), 0), goal)
        self.c = catalogue
        self.target = goal
        self.quota = quota
        self.required = list(required)
        self.req_set = set(required)
        self.free = sorted(
            n for n, p in catalogue.positions.items()
            if p.intermediate and p.runnable and n not in forbidden and n not in self.req_set
        )
        self.min_cost = {n: catalogue.min_cost(n) for n in catalogue.positions}
        self.expanded = 0

    def __repr__(self):
        return "%s -> %s" % (self.initial[0], self.target)

    def done(self, used, k):
        return len(used) >= self.quota and k == len(self.required)

    def actions(self, state):
        self.expanded += 1
        current, used, k = state
        pending = len(self.required) - k
        heading = self.c.heading_of(used)
        moves = []
        for name, spec in self.c.positions.items():
            if not spec.runnable or not self.c.transition_ok(current, name):
                continue
            if self.c.heading_after(heading, name) is None:
                continue
            if name == self.target:
                if self.done(used, k):
                    moves.append(name)
            elif name in self.req_set:
                if k < len(self.required) and name == self.required[k] and name not in used:
                    moves.append(name)
            elif spec.intermediate:
                if name in self.free and name not in used and len(used) + pending < self.quota:
                    moves.append(name)
            elif name in CONNECTORS:
                moves.append(name)
        return moves

    def result(self, state, action):
        current, used, k = state
        if self.c.positions[action].intermediate:
            used = used | {action}
        if k < len(self.required) and action == self.required[k]:
            k += 1
        return (action, used, k)

    def goal_test(self, state):
        return state[0] == self.target and self.done(state[1], state[2])

    def path_cost(self, cost, state1, action, state2):
        return cost + self.c.cost(state1[0], action)

    def h(self, node):
        current, used, k = node.state
        if self.goal_test(node.state):
            return 0.0
        missing = self.required[k:]
        estimate = sum(self.min_cost[m] for m in missing)
        extra = self.quota - len(used) - len(missing)
        if extra > 0:
            pool = sorted(self.min_cost[n] for n in self.free if n not in used)
            estimate += sum(pool[:extra])
        return estimate + self.min_cost[self.target]


def check_config(catalogue: Catalogue) -> list[str]:
    errors = []
    if SKELETON[0] != catalogue.initial or SKELETON[-1] != catalogue.goal:
        errors.append("SKELETON must start with %s and end with %s" % (catalogue.initial, catalogue.goal))
    missing = [m for m in catalogue.mandatory if m not in SKELETON]
    if missing:
        errors.append("SKELETON is missing mandatory: %s" % ", ".join(missing))
    pairs = list(zip(SKELETON, SKELETON[1:]))
    for pair in pairs:
        if pair not in GAPS:
            errors.append("no GAPS entry for %s -> %s" % pair)
    for pair, (quota, required) in GAPS.items():
        if quota < len(required):
            errors.append("gap %s -> %s: quota %d < %d required" % (pair + (quota, len(required))))
        for r in required:
            spec = catalogue.positions.get(r)
            if spec is None or not spec.intermediate or not spec.runnable:
                errors.append("gap %s -> %s: %s is not a runnable intermediate" % (pair + (r,)))
    seen = {}
    for pair, (quota, required) in GAPS.items():
        for r in required:
            if r in seen:
                errors.append("%s is required in two gaps: %s -> %s and %s -> %s" % ((r,) + seen[r] + pair))
            seen[r] = pair
    total = sum(GAPS[p][0] for p in pairs if p in GAPS)
    if total < catalogue.min_intermediate:
        errors.append("quotas add up to %d intermediates, need at least %d" % (total, catalogue.min_intermediate))
    return errors


def plan(catalogue: Catalogue, seed: int | None = None, verbose: bool = False) -> list[str]:
    errors = check_config(catalogue)
    if errors:
        raise ValueError("; ".join(errors))
    sequence = [SKELETON[0]]
    used = set(AVOID)
    for start, goal in zip(SKELETON, SKELETON[1:]):
        quota, required = GAPS[(start, goal)]
        problem = GapProblem(catalogue, start, goal, quota, required, used)
        node = astar_search(problem)
        if node is None:
            raise RuntimeError("no legal bridge %s -> %s with quota %d "
                               "(postures and heading must both line up)" % (start, goal, quota))
        bridge = node.solution()
        if verbose:
            print("  gap %-14s -> %-14s quota %d  %5.1fs  %4d expanded  %s" % (
                start, goal, quota, node.path_cost, problem.expanded, " > ".join(bridge)))
        sequence += bridge
        used |= {n for n in bridge if catalogue.positions[n].intermediate}
    return sequence

def _report(catalogue: Catalogue, sequence: list[str]) -> int:
    errors = catalogue.check(sequence)
    width = max(len(n) for n in sequence) if sequence else 10
    prev = None
    for i, name in enumerate(sequence, 1):
        p = catalogue.positions[name]
        tag = "mandatory" if name in catalogue.mandatory else (
            "intermediate" if p.intermediate else "")
        print(f"  {i:2d}. {name:<{width}}  {catalogue.cost(prev, name):5.1f}s  {tag}")
        prev = name
    print(f"\n  total {catalogue.duration(sequence):.1f}s "
          f"/ {catalogue.max_duration_s:.0f}s limit")
    distinct = len({n for n in sequence if catalogue.positions[n].intermediate})
    print(f"  distinct intermediate positions: {distinct} "
          f"(min {catalogue.min_intermediate})")
    if errors:
        print("\n  INVALID:")
        for e in errors:
            print(f"    - {e}")
        return 1
    print("\n  valid")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--validate", metavar="PLAN.json",
                    help="check an existing plan instead of generating one")
    ap.add_argument("-o", "--out", metavar="PLAN.json",
                    help="where to write the generated plan")
    ap.add_argument("--name", default="algorithm-A plan")
    ap.add_argument("--seed", type=int)
    args = ap.parse_args(argv)

    catalogue = Catalogue.load()

    if args.validate:
        data = json.loads(Path(args.validate).read_text())
        sequence = [s["position"] for s in data["steps"]]
        print(f"{args.validate}: {data.get('name', 'unnamed')}\n")
        return _report(catalogue, sequence)

    print(f"{args.name}\n")
    sequence = plan(catalogue, seed=args.seed, verbose=True)
    print()
    rc = _report(catalogue, sequence)

    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = ROOT / out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(
            {"name": args.name, "steps": [{"position": n} for n in sequence]},
            indent=2) + "\n")
        print(f"\n  -> {args.out}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
