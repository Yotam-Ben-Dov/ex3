import os
import sys
import tempfile
import random
import subprocess
import importlib.util
import pytest

# Path to your generate.py script
SCRIPT_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__),
                 os.pardir,
                 "generate.py")
)


@pytest.fixture
def load_module():
    """Dynamically import generate.py as a module."""
    spec = importlib.util.spec_from_file_location("generate", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def tmp_grammar(tmp_path):
    """Helper to write a temporary grammar file."""
    def _make(contents: str):
        fn = tmp_path / "g.txt"
        fn.write_text(contents.strip() + "\n")
        return str(fn)
    return _make


def test_multiword_terminal(load_module, tmp_grammar):
    # Test that a multi-word terminal (e.g. "chief of staff") expands correctly
    grammar = """
    1 ROOT N
    1 N chief of staff
    """
    path = tmp_grammar(grammar)
    pcfg = load_module.PCFG.from_file(path)
    out = pcfg.random_sent()
    # Expect exactly those three words, joined by spaces
    assert out == "chief of staff"


def test_random_expansion_exact_upper_bound(load_module, tmp_grammar, monkeypatch):
    # When random.random() returns 1.0, random_expansion should fall back to last rule
    grammar = """
    1 ROOT A
    2 A x
    5 A y
    """
    path = tmp_grammar(grammar)
    pcfg = load_module.PCFG.from_file(path)
    # Total weight for A is 7.  If random() == 1.0, p=7.0 → fallback to last RHS
    monkeypatch.setattr(random, "random", lambda: 1.0)
    assert pcfg.random_expansion("A") == ["y"]


def test_cli_zero_n(tmp_path):
    # -n 0 should produce no output
    grammar_file = tmp_path / "gram.txt"
    grammar_file.write_text("1 ROOT hello\n")
    proc = subprocess.run(
        [sys.executable, SCRIPT_PATH, str(grammar_file), "-n", "0"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    assert proc.returncode == 0
    assert proc.stdout == ""


def test_cli_negative_n(tmp_path):
    # -n negative acts like zero iterations → no output, no crash
    grammar_file = tmp_path / "gram.txt"
    grammar_file.write_text("1 ROOT hi\n")
    proc = subprocess.run(
        [sys.executable, SCRIPT_PATH, str(grammar_file), "-n", "-5"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    assert proc.returncode == 0
    assert proc.stdout == ""


def test_unreachable_nonterminals(load_module, tmp_grammar):
    # Grammar contains an extra rule for X, but ROOT→a is the only used path
    grammar = """
    1 ROOT a
    1 X unused
    """
    path = tmp_grammar(grammar)
    pcfg = load_module.PCFG.from_file(path)
    # random_sent should ignore X entirely and just return "a"
    assert pcfg.random_sent() == "a"
    # But the rule X still lives in the data structures
    assert "X" in pcfg._rules


def test_comments_and_blank_lines_only(load_module, tmp_grammar):
    # A file with only comments and blank lines yields no rules.
    contents = """
    # just a comment

    # another comment
    """
    path = tmp_grammar(contents)
    pcfg = load_module.PCFG.from_file(path)
    # No rules → ROOT is treated as terminal
    assert pcfg.is_terminal("ROOT")
    assert pcfg.random_sent() == "ROOT"


def test_file_not_found(tmp_path):
    # Invoking with a nonexistent file should exit nonzero with our error message
    missing = tmp_path / "does_not_exist.txt"
    proc = subprocess.run(
        [sys.executable, SCRIPT_PATH, str(missing)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    assert proc.returncode != 0
    assert "Error: file not found" in proc.stderr


def test_from_file_malformed_line(load_module, tmp_grammar):
    # A line with fewer than 3 fields should trigger ValueError on unpack
    bad = "1 S_only_two_fields\n"
    path = tmp_grammar(bad)
    with pytest.raises(ValueError):
        load_module.PCFG.from_file(path)


def test_weight_sums(load_module, tmp_grammar):
    # Verify that _sums[lhs] equals the sum of the listed weights
    grammar = """
    1 ROOT A B
    2 A x
    3 A y
    4 A z
    """
    path = tmp_grammar(grammar)
    pcfg = load_module.PCFG.from_file(path)
    assert pytest.approx(pcfg._sums["A"]) == 2 + 3 + 4
    assert pytest.approx(pcfg._sums["ROOT"]) == 1.0


def test_is_terminal_on_unknown_symbol(load_module):
    # Any symbol not present in _rules is considered terminal
    mod = load_module
    pcfg = mod.PCFG()
    assert pcfg.is_terminal("FOO")
    # Once we add a rule for FOO, it's no longer terminal
    pcfg.add_rule("FOO", ["bar"], 1.0)
    assert not pcfg.is_terminal("FOO")
