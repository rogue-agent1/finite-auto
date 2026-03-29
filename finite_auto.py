#!/usr/bin/env python3
"""finite_auto - Deterministic and non-deterministic finite automata."""
import sys

class DFA:
    def __init__(self, states, alphabet, transitions, start, accept):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.transitions = transitions
        self.start = start
        self.accept = set(accept)

    def accepts(self, string):
        state = self.start
        for ch in string:
            key = (state, ch)
            if key not in self.transitions:
                return False
            state = self.transitions[key]
        return state in self.accept

    def minimize(self):
        non_accept = self.states - self.accept
        partitions = [self.accept, non_accept]
        partitions = [p for p in partitions if p]
        changed = True
        while changed:
            changed = False
            new_parts = []
            for group in partitions:
                splits = {}
                for state in group:
                    sig = tuple(
                        next((i for i, p in enumerate(partitions) if self.transitions.get((state, a)) in p), -1)
                        for a in sorted(self.alphabet))
                    splits.setdefault(sig, set()).add(state)
                if len(splits) > 1:
                    changed = True
                new_parts.extend(splits.values())
            partitions = new_parts
        return len(partitions)

class NFA:
    def __init__(self, states, alphabet, transitions, start, accept):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.transitions = transitions
        self.start = start
        self.accept = set(accept)

    def _epsilon_closure(self, states):
        stack = list(states)
        closure = set(states)
        while stack:
            s = stack.pop()
            for ns in self.transitions.get((s, ""), []):
                if ns not in closure:
                    closure.add(ns)
                    stack.append(ns)
        return closure

    def accepts(self, string):
        current = self._epsilon_closure({self.start})
        for ch in string:
            next_states = set()
            for s in current:
                next_states.update(self.transitions.get((s, ch), []))
            current = self._epsilon_closure(next_states)
        return bool(current & self.accept)

def test():
    dfa = DFA(
        states={0, 1, 2},
        alphabet={"a", "b"},
        transitions={(0,"a"):1, (0,"b"):0, (1,"a"):1, (1,"b"):2, (2,"a"):1, (2,"b"):0},
        start=0, accept={2})
    assert dfa.accepts("ab")
    assert dfa.accepts("aab")
    assert not dfa.accepts("a")
    assert not dfa.accepts("")
    assert dfa.accepts("abab")
    nfa = NFA(
        states={0, 1, 2},
        alphabet={"a", "b"},
        transitions={(0,"a"):[0,1], (0,"b"):[0], (1,"b"):[2]},
        start=0, accept={2})
    assert nfa.accepts("ab")
    assert nfa.accepts("aab")
    assert nfa.accepts("bab")
    assert not nfa.accepts("a")
    assert not nfa.accepts("")
    nfa2 = NFA(
        states={0, 1, 2},
        alphabet={"a"},
        transitions={(0,""):[1], (1,"a"):[2]},
        start=0, accept={2})
    assert nfa2.accepts("a")
    assert not nfa2.accepts("")
    n = dfa.minimize()
    assert n <= 3
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("finite_auto: Finite automata. Use --test")
