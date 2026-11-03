import math
from collections import Counter

from aima.search import Node

failure = Node('failure', path_cost=math.inf)
cutoff = Node('cutoff', path_cost=math.inf)


def path_actions(node):
    if node is None:
        return []
    if node.parent is None:
        return []
    return path_actions(node.parent) + [node.action]


def path_states(node):
    if node in (cutoff, failure, None):
        return []
    return path_states(node.parent) + [node.state]


class CountCalls:

    def __init__(self, obj):
        self._object = obj
        self._counts = Counter()

    def __getattr__(self, attr):
        self._counts[attr] += 1
        return getattr(self._object, attr)


def myLen(node):
    return 0 if node.parent is None else (1 + myLen(node.parent))


def report(searchers, problems, verbose=True):
    for searcher in searchers:
        print(searcher.__name__ + ':')
        total_counts = Counter()
        for p in problems:
            prob = CountCalls(p)
            soln = searcher(prob)
            counts = Counter(nodes=prob._counts['result'], goal=prob._counts['goal_test'],
                             cost=soln.path_cost, actions=myLen(soln))
            total_counts += counts
            if verbose:
                report_counts(counts, str(p)[:40])
        report_counts(total_counts, 'TOTAL\n')


def report_counts(counts, name):
    print('{:9,d} nodes |{:9,d} goal |{:7.1f} cost |{:8,d} actions | {}'.format(
        counts['nodes'], counts['goal'], counts['cost'], counts['actions'], name))
