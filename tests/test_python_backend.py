from __future__ import annotations

import ast

import pytest

from aicl.backend.python import compile_program
from aicl.errors import AICLError
from aicl.semantics import run_function
from aicl.syntax import parse_module


SOURCE = """aicl 0.1
c ceiling:i64 = 10
f clamp(x:i64,lo:i64,hi:i64)->i64 !pure = max(lo,min(hi,x))
f inc(x:i64)->i64 !pure = x + 1
f mapped(xs:List[i64])->List[i64] !pure = xs |> map(inc)
f clean(xs:List[Str])->List[Str] !pure = xs |> map(trim) |> filter(not_empty) |> unique
f half(x:f64)->f64 !pure = x / 2.0
f guard(a:i64,b:i64)->bool !pure = a >= b && b != 0
f limited(x:i64)->i64 !pure = min(x,ceiling)
"""


@pytest.fixture()
def program():
    return parse_module(SOURCE)


def test_cpython_backend_matches_reference_interpreter(program):
    compiled = compile_program(program)
    cases = {
        "clamp": [[15, 0, 10], [-5, 0, 10], [4, 0, 10]],
        "inc": [[0], [-10], [99]],
        "mapped": [[[1, 2, 3]], [[]], [[-2, 5]]],
        "clean": [[[" a ", "", "b", "a", "  "]], [[]], [["x", " x "]]],
        "half": [[8.0], [3.0], [-2.0]],
        "guard": [[3, 2], [1, 2], [0, 0]],
        "limited": [[20], [-5], [10]],
    }
    for function, inputs in cases.items():
        for arguments in inputs:
            expected = run_function(program, function, arguments)
            assert compiled.run_function(function, arguments) == expected


def test_cpython_backend_generates_restricted_python_ast(program):
    compiled = compile_program(program)
    tree = ast.parse(compiled.python_source)
    assert compiled._namespace["__builtins__"] == {}
    assert not any(
        isinstance(node, (ast.Import, ast.ImportFrom, ast.Attribute, ast.Subscript))
        for node in ast.walk(tree)
    )


def test_cpython_backend_checks_argument_types(program):
    compiled = compile_program(program)
    with pytest.raises(AICLError, match="Argument x must match i64"):
        compiled.run_function("clamp", [True, 0, 10])


def test_cpython_backend_rejects_unknown_functions(program):
    compiled = compile_program(program)
    with pytest.raises(AICLError, match="does not exist"):
        compiled.run_function("missing", [])


def test_cpython_backend_checks_before_lowering():
    bad = parse_module("aicl 0.1\nf bad(x:i64)->Str !pure = x\n")
    with pytest.raises(AICLError):
        compile_program(bad)


def test_cpython_backend_matches_conditional_reference_semantics():
    program = parse_module("""aicl 0.2
f abs_value(x:i64)->i64 !pure = if x >= 0 {x} else {-x}
f safe_remainder(x:i64)->i64 !pure = if x == 0 {0} else {10 % x}
f classify(x:i64)->Str !pure = if x == 0 {"zero"} else {if x > 0 {"positive"} else {"negative"}}
""")
    compiled = compile_program(program)
    for name, arguments in [
        ("abs_value", [-8]), ("abs_value", [5]),
        ("safe_remainder", [0]), ("safe_remainder", [4]),
        ("classify", [0]), ("classify", [-3]), ("classify", [3]),
    ]:
        expected = run_function(program, name, arguments)
        assert compiled.run_function(name, arguments) == expected

    
def test_cpython_backend_rejects_i64_arithmetic_and_negation_overflow():
    addition = parse_module("aicl 0.1\nf add_one(x:i64)->i64 !pure = x + 1\n")
    compiled_addition = compile_program(addition)
    with pytest.raises(AICLError, match="Signed i64 arithmetic overflow"):
        compiled_addition.run_function("add_one", [2**63 - 1])

    negation = parse_module("aicl 0.1\nf negate(x:i64)->i64 !pure = -x\n")
    compiled_negation = compile_program(negation)
    with pytest.raises(AICLError, match="Signed i64 arithmetic overflow"):
        compiled_negation.run_function("negate", [-(2**63)])


def test_cpython_backend_matches_reference_for_immutable_blocks():
    program=parse_module("""aicl 0.2
f calculate(x:i64)->i64 !pure = { let doubled:i64 = x * 2; let adjusted:i64 = doubled + 1; adjusted }
f choose(x:i64)->i64 !pure = if x > 0 { let positive:i64 = x; positive } else { 0 }
""")
    compiled=compile_program(program)
    for name,args in [("calculate",[0]),("calculate",[9]),("choose",[5]),("choose",[-2])]:
        assert compiled.run_function(name,args)==run_function(program,name,args)



def test_cpython_backend_matches_reference_for_list_literals_and_indexing():
    program=parse_module("""aicl 0.2
f first()->i64 !pure = [10,20,30][0]
f nested()->i64 !pure = [[1,2],[3,4]][1][0]
f at(xs:List[i64],i:i64)->i64 !pure = xs[i]
""")
    compiled=compile_program(program)
    for name,args in [("first",[]),("nested",[]),("at",[[4,8,12],2])]:
        assert compiled.run_function(name,args)==run_function(program,name,args)
    with pytest.raises(AICLError,match="out of bounds"):
        compiled.run_function("at",[[4,8],2])
