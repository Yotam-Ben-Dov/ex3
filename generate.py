from collections import defaultdict
import random
import argparse
import sys

class PCFG(object):
    def __init__(self):
        self._rules = defaultdict(list)
        self._sums = defaultdict(float)

    def add_rule(self, lhs, rhs, weight):
        assert isinstance(lhs, str)
        assert isinstance(rhs, list)
        self._rules[lhs].append((rhs, weight))
        self._sums[lhs] += weight

    @classmethod
    def from_file(cls, filename):
        grammar = PCFG()
        with open(filename) as fh:
            for line in fh:
                line = line.split("#")[0].strip()
                if not line:
                    continue
                w, l, r = line.split(None, 2)
                r = r.split()
                w = float(w)
                grammar.add_rule(l, r, w)
        return grammar

    def is_terminal(self, symbol):
        return symbol not in self._rules

    def gen(self, symbol):
        if self.is_terminal(symbol):
            return symbol
        expansion = self.random_expansion(symbol)
        return " ".join(self.gen(s) for s in expansion)

    def gen_tree(self, symbol, indent=0):
        if self.is_terminal(symbol):
            return symbol
        
        expansion = self.random_expansion(symbol)
        
        if len(expansion) == 1:
            child_result = self.gen_tree(expansion[0], indent + len(symbol) + 2)
            return f"({symbol} {child_result})"
        
        # For multiple children, format with proper indentation
        result = f"({symbol}"
        for i, child in enumerate(expansion):
            if i == 0:
                child_result = self.gen_tree(child, indent + len(symbol) + 2)
                result += f" {child_result}"
            else:
                child_indent = indent + len(symbol) + 2
                child_result = self.gen_tree(child, child_indent)
                result += f"\n{' ' * child_indent}{child_result}"
        result += ")"
        return result

    def random_sent(self):
        return self.gen("ROOT")

    def random_tree(self):
        return self.gen_tree("ROOT")

    def random_expansion(self, symbol):
        """ Selects a RHS for `symbol` with probability proportional to its weight. """
        target = random.random() * self._sums[symbol]
        for rhs, weight in self._rules[symbol]:
            target -= weight
            if target < 0:
                return rhs
        return self._rules[symbol][-1][0]  # Fallback

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Generate sentences from a PCFG grammar")
    parser.add_argument("grammar_file", help="Path to the grammar file")
    parser.add_argument("-n", "--num", type=int, default=1, help="Number of sentences to generate (default: 1)")
    parser.add_argument("-t", "--tree", action="store_true", help="Generate bracketed tree structures")
    args = parser.parse_args()

    try:
        pcfg = PCFG.from_file(args.grammar_file)
    except FileNotFoundError:
        sys.exit(f"Error: file not found: {args.grammar_file}")

    for _ in range(args.num):
        if args.tree:
            print(pcfg.random_tree())
        else:
            print(pcfg.random_sent())