from __future__ import annotations
import argparse
import sys

from aima.search import (astar_search, breadth_first_graph_search,
                         depth_first_graph_search, uniform_cost_search)

from planner.catalogue import Catalogue
from planner.plan import AVOID, GAPS, SKELETON, GapProblem
from planner.reporting import report

STRATEGIES = [breadth_first_graph_search, depth_first_graph_search, uniform_cost_search, astar_search]


def story_gaps(catalogue: Catalogue) -> list[GapProblem]:
    used = set(AVOID)
    problems = []
    for start, goal in zip(SKELETON, SKELETON[1:]):
        quota, required = GAPS[(start, goal)]
        problems.append(GapProblem(catalogue, start, goal, quota, required, used))
        node = astar_search(GapProblem(catalogue, start, goal, quota, required, used))
        used = used | {n for n in node.solution() if catalogue.positions[n].intermediate}
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="StandInit")
    ap.add_argument("--goal", default="Hello")
    ap.add_argument("--quota", type=int, default=3)
    args = ap.parse_args(argv)

    catalogue = Catalogue.load()

    print("== the story's gaps ==\n")
    report(STRATEGIES, story_gaps(catalogue))

    print("== one free gap: %s -> %s, any %d intermediates ==\n" % (args.start, args.goal, args.quota))
    report(STRATEGIES, [GapProblem(catalogue, args.start, args.goal, args.quota, [], set(AVOID))],
           verbose=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
