"""
cgt.py

setup:

  pip install pyan3 pydot

examples:

  pyan3 example.py --dot | dot -Tsvg -o out.svg
  pyan3 example.py --dot | python3 cgt.py -a example__level_3 | dot -Tsvg -o out.svg
  pyan3 example.py --dot | python3 cgt.py -d example__level_3 | dot -Tsvg -o out.svg
"""

import argparse
import pydot
import sys
from collections import defaultdict


class CallGraph():
    def __init__(self, nodes, parents, children):
        self.nodes = nodes
        self.parents = parents
        self.children = children


def build_call_graph(g):
    # keys are node name, values are sets of node names
    nodes = set()
    parents = defaultdict(set)
    children = defaultdict(set)

    def _build_call_graph(g):
        nonlocal parents, children

        for e in g.get_edges():
            src = e.get_source()
            dst = e.get_destination()
            parents[dst].add(src)
            children[src].add(dst)

        for n in g.get_nodes():
            nodes.add(n.get_name())

        for sg in g.get_subgraphs():
            _build_call_graph(sg)

    _build_call_graph(g)

    return CallGraph(nodes, parents, children)


def filter_call_graph_ancestors(call_graph, targets):
    seen = set(targets)
    queue = list(seen)

    while queue:
        node = queue[0]
        queue = queue[1:]

        for parent in call_graph.parents[node]:
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)

    new_parents = defaultdict(set)
    for child, parents in call_graph.parents.items():
        new_parents[child] = parents & seen

    new_children = defaultdict(set)
    for parent, children in call_graph.parents.items():
        new_children[parent] = children & seen

    return CallGraph(seen, new_parents, new_children)


def filter_call_graph_descendents(call_graph, targets):
    seen = set(targets)
    queue = list(seen)

    while queue:
        node = queue[0]
        queue = queue[1:]

        for child in call_graph.children[node]:
            if child not in seen:
                seen.add(child)
                queue.append(child)

    new_parents = defaultdict(set)
    for child, parents in call_graph.parents.items():
        new_parents[child] = parents & seen

    new_children = defaultdict(set)
    for parent, children in call_graph.parents.items():
        new_children[parent] = children & seen

    return CallGraph(seen, new_parents, new_children)


def filter_graph(g, call_graph):
    nodes = {n.get_name(): n for n in g.get_nodes()}
    edges = g.get_edges()

    referenced = set()
    for e in edges:
        src = e.get_source()
        dst = e.get_destination()
        if src in call_graph.nodes and dst in call_graph.nodes:
            referenced.add(src)
            referenced.add(dst)
        else:
            g.del_edge(src, dst)

    for name, _ in list(nodes.items()):
        if name not in referenced and name not in call_graph.nodes:
            g.del_node(name)

    for sg in g.get_subgraphs():
        filter_graph(sg, call_graph)


parser = argparse.ArgumentParser()
parser.add_argument("-a", "--ancestors", dest="ancestors", action="store_true")
parser.add_argument("-d", "--descendents", dest="descendents", action="store_true")

args, remaining = parser.parse_known_args()
targets = list(remaining)
if args.ancestors and args.descendents:
    print("error: cannot use ancestors and descendents mode at the same time", file=sys.stderr)
    sys.exit(1)

graphs = pydot.graph_from_dot_data(sys.stdin.read())
if not graphs:
    print("error: no graph", file=sys.stderr)
    sys.exit(2)
graph = graphs[0]

call_graph = build_call_graph(graph)
if args.ancestors:
    call_graph = filter_call_graph_ancestors(call_graph, targets)
if args.descendents:
    call_graph = filter_call_graph_descendents(call_graph, targets)
call_graph = filter_graph(graph, call_graph)

sys.stdout.write(graph.to_string())
