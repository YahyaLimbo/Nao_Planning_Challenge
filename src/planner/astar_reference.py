from __future__ import annotations

import argparse
import heapq
import itertools
import json
import sys
from pathlib import Path

from planner.catalogue import ROOT, Catalogue


class MinTimePlanner:
    def __init__(self, catalogue: Catalogue):
        self.c = catalogue
        self.mandatory = list(catalogue.mandatory)
        self.m_index = {n: i for i, n in enumerate(self.mandatory)}
        self.m_full = (1 << len(self.mandatory)) - 1
        self.intermediates = sorted(
            p.name for p in catalogue.intermediates if p.runnable
        )
        self.i_index = {n: i for i, n in enumerate(self.intermediates)}
        self.min_cost = {n: catalogue.min_cost(n) for n in catalogue.positions}
        self.expanded = 0

    def advance(self, m_mask: int, i_mask: int, name: str) -> tuple[int, int]:
        if name in self.m_index:
            m_mask |= 1 << self.m_index[name]
        if name in self.i_index:
            i_mask |= 1 << self.i_index[name]
        return m_mask, i_mask

    def is_goal(self, current: str, m_mask: int, i_mask: int) -> bool:
        return (
            current == self.c.goal
            and m_mask == self.m_full
            and bin(i_mask).count("1") >= self.c.min_intermediate
        )

    def h(self, current: str, m_mask: int, i_mask: int) -> float:
        remaining = sum(
            self.min_cost[m]
            for m in self.mandatory
            if not m_mask & (1 << self.m_index[m])
        )
        needed = self.c.min_intermediate - bin(i_mask).count("1")
        if needed > 0:
            unused = sorted(
                self.min_cost[n]
                for n in self.intermediates
                if not i_mask & (1 << self.i_index[n])
            )
            remaining += sum(unused[:needed])
        if not self.is_goal(current, m_mask, i_mask):
            remaining += self.min_cost[self.c.goal]
        return remaining

    def successors(self, current: str, i_mask: int):
        heading = self.c.heading_of(n for n in self.intermediates if i_mask & (1 << self.i_index[n]))
        for name, spec in self.c.positions.items():
            if not spec.runnable:
                continue
            if name in self.i_index and i_mask & (1 << self.i_index[name]):
                continue
            if not self.c.transition_ok(current, name):
                continue
            if self.c.heading_after(heading, name) is None:
                continue
            yield name

    def search(self) -> tuple[list[str] | None, float, str]:
        start_state = self.advance(0, 0, self.c.initial)
        start = (self.c.initial,) + start_state
        g0 = self.c.cost(None, self.c.initial)

        counter = itertools.count()
        best_g = {start: g0}
        came_from: dict[tuple, tuple] = {}
        frontier = [(g0 + self.h(*start), self.h(*start), next(counter), start)]

        while frontier:
            f, _, _, state = heapq.heappop(frontier)
            current, m_mask, i_mask = state
            g = best_g[state]
            if f > self.c.max_duration_s:
                return None, f, "no plan fits the time budget"
            if self.is_goal(current, m_mask, i_mask):
                return self.rebuild(came_from, state), g, "ok"
            self.expanded += 1

            for name in self.successors(current, i_mask):
                step = self.c.cost(current, name)
                nxt = (name,) + self.advance(m_mask, i_mask, name)
                ng = g + step
                if ng >= best_g.get(nxt, float("inf")):
                    continue
                nh = self.h(*nxt)
                if ng + nh > self.c.max_duration_s:
                    continue
                best_g[nxt] = ng
                came_from[nxt] = state
                heapq.heappush(frontier, (ng + nh, nh, next(counter), nxt))

        return None, 0.0, "search exhausted without reaching the goal"

    def rebuild(self, came_from: dict, state: tuple) -> list[str]:
        path = [state[0]]
        while state in came_from:
            state = came_from[state]
            path.append(state[0])
        return list(reversed(path))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", metavar="PLAN.json")
    args = ap.parse_args(argv)

    catalogue = Catalogue.load()
    planner = MinTimePlanner(catalogue)
    sequence, total, status = planner.search()

    if sequence is None:
        print("no plan: %s" % status)
        return 1

    width = max(len(n) for n in sequence)
    prev = None
    for i, name in enumerate(sequence, 1):
        step = catalogue.cost(prev, name)
        tag = "mandatory" if name in catalogue.mandatory else (
            "intermediate" if catalogue.positions[name].intermediate else "")
        print("  %2d. %-*s %6.1fs  %s" % (i, width, name, step, tag))
        prev = name

    distinct = len({n for n in sequence if catalogue.positions[n].intermediate})
    print()
    print("  total %.1fs / %.0fs   nodes expanded %d" % (
        total, catalogue.max_duration_s, planner.expanded))
    print("  distinct intermediates %d (min %d)" % (
        distinct, catalogue.min_intermediate))
    errors = catalogue.check(sequence)
    print("  check(): %s" % (errors or "valid"))

    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = ROOT / out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(
            {"name": "A* minimum time (reference)",
             "steps": [{"position": n} for n in sequence]}, indent=2) + "\n")
        print("  -> %s" % args.out)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
