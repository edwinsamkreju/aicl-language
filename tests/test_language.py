from __future__ import annotations
from pathlib import Path
import pytest
from aicl.errors import AICLError
from aicl.ir import canonical_json,module_hash
from aicl.patch import apply_patch_text
from aicl.semantics import run_function
from aicl.syntax import parse_module
ROOT=Path(__file__).resolve().parents[1]
def source(name): return (ROOT/"examples"/name).read_text(encoding="utf-8")
def test_clamp_executes_and_checks_types():
 p=parse_module(source("clamp.aicl"))
 assert run_function(p,"clamp",[15,0,10])==10
 assert run_function(p,"clamp",[-4,0,10])==0
 assert run_function(p,"clamp",[4,0,10])==4
def test_pipeline_map_filter_unique():
 p=parse_module(source("text_pipeline.aicl"))
 assert run_function(p,"clean",[[" A ","","B","A"," B "]])==["A","B"]
def test_canonical_ir_and_hash_are_deterministic():
 a=parse_module(source("clamp.aicl")); b=parse_module("\n"+source("clamp.aicl"))
 assert canonical_json(a)==canonical_json(b); assert module_hash(a)==module_hash(b)
 rendered=canonical_json(a); assert '"id": "n:clamp:body"' in rendered; assert '"type": "i64"' in rendered
def test_pipeline_ir_keeps_callback_type():
 assert '"type": "Fn[Str,Str]"' in canonical_json(parse_module(source("text_pipeline.aicl")))
def test_bad_type_is_rejected():
 from aicl.semantics import check_program
 with pytest.raises(AICLError,match="Cannot apply"): check_program(parse_module("aicl 0.1\nf wrong(x:Str)->i64 !pure = x + 1\n"))
def test_patch_is_hash_guarded_and_transactional():
 original=source("patchable.aicl"); p=parse_module(original)
 patch={"base_hash":module_hash(p),"operations":[{"op":"replace_body","function":"scale","expression":"x * 3"}]}
 updated=apply_patch_text(original,patch); assert "x * 3" in updated
 assert run_function(parse_module(updated),"scale",[7])==21
 with pytest.raises(AICLError,match="Stale base hash"): apply_patch_text(original,{**patch,"base_hash":"sha256:stale"})
def test_unary_boolean_operator_and_constants():
 p=parse_module("aicl 0.1\nc offset:i64 = 4\nf invert(x:bool)->bool !pure = !x\nf add_offset(x:i64)->i64 !pure = x + offset\n")
 assert run_function(p,"invert",[True]) is False; assert run_function(p,"add_offset",[8])==12
def test_i64_literal_range_is_checked():
 from aicl.semantics import check_program
 with pytest.raises(AICLError,match="outside the signed i64 range"): check_program(parse_module("aicl 0.1\nf too_large()->i64 !pure = 9223372036854775808\n"))
def test_patch_rejects_type_invalid_candidate():
 original=source("patchable.aicl")
 patch={"base_hash":module_hash(parse_module(original)),"operations":[{"op":"replace_body","function":"scale","expression":'"not an integer"'}]}
 with pytest.raises(AICLError,match="expected i64"): apply_patch_text(original,patch)

def test_interpreter_rejects_wrong_runtime_argument_types():
 from aicl.semantics import Interpreter
 p=parse_module("aicl 0.1\nf identity(x:i64)->i64 !pure = x\n")
 with pytest.raises(AICLError,match="Argument x must match i64"):
  Interpreter(p).call("identity",[True])

def test_function_parameters_shadow_module_constants_consistently():
 p=parse_module("aicl 0.1\nc value:i64 = 3\nf use(value:i64)->i64 !pure = value\n")
 assert run_function(p,"use",[9])==9

def test_i64_arithmetic_overflow_is_rejected():
 p=parse_module("aicl 0.1\nf overflow(x:i64)->i64 !pure = x + 1\n")
 with pytest.raises(AICLError,match="i64 arithmetic overflow"):
  run_function(p,"overflow",[2**63-1])

def test_i64_negation_overflow_is_rejected():
 p=parse_module("aicl 0.1\nf negate(x:i64)->i64 !pure = -x\n")
 with pytest.raises(AICLError,match="i64 arithmetic overflow"):
  run_function(p,"negate",[-(2**63)])


def test_aicl_02_conditional_expression_and_nested_branches():
 p=parse_module("aicl 0.2\nf abs_value(x:i64)->i64 !pure = if x >= 0 {x} else {-x}\nf classify(x:i64)->Str !pure = if x == 0 {\"zero\"} else {if x > 0 {\"positive\"} else {\"negative\"}}\n")
 assert run_function(p,"abs_value",[-7])==7
 assert run_function(p,"abs_value",[4])==4
 assert run_function(p,"classify",[0])=="zero"
 assert run_function(p,"classify",[-2])=="negative"


def test_conditional_evaluates_only_selected_branch():
 p=parse_module("aicl 0.2\nf safe_remainder(x:i64)->i64 !pure = if x == 0 {0} else {10 % x}\n")
 assert run_function(p,"safe_remainder",[0])==0
 assert run_function(p,"safe_remainder",[3])==1


def test_conditional_requires_boolean_condition_and_matching_branch_types():
 from aicl.semantics import check_program
 with pytest.raises(AICLError,match="if condition"):
  check_program(parse_module("aicl 0.2\nf bad(x:i64)->i64 !pure = if x {1} else {2}\n"))
 with pytest.raises(AICLError,match="if branches"):
  check_program(parse_module("aicl 0.2\nf bad(x:bool)->i64 !pure = if x {1} else {\"two\"}\n"))



def test_conditional_expression_is_rejected_in_aicl_01():
 with pytest.raises(AICLError,match="require AICL 0.2"):
  parse_module("""aicl 0.1
f choose(x:i64)->i64 !pure = if x > 0 {x} else {0}
""")


def test_conditional_expression_is_accepted_in_aicl_02_and_ir_is_versioned():
 from aicl.ir import ir_document
 program=parse_module("""aicl 0.2
f choose(x:i64)->i64 !pure = if x > 0 {x} else {0}
""")
 document=ir_document(program)
 assert document["ir"]["schema"]=="aicl-ir/0.2"
 assert document["ir"]["functions"][0]["body"]["op"]=="if"


def test_aicl_02_immutable_block_bindings_and_scope():
    program=parse_module("""aicl 0.2
f calculate(x:i64)->i64 !pure = { let doubled:i64 = x * 2; let adjusted:i64 = doubled + 1; adjusted }
""")
    assert run_function(program,"calculate",[9])==19
    assert canonical_json(program).count('"op": "let"') == 2


def test_aicl_02_block_binding_type_annotation_is_checked():
    from aicl.semantics import check_program
    program=parse_module("""aicl 0.2
f invalid(x:i64)->i64 !pure = { let label:Str = x; 0 }
""")
    with pytest.raises(AICLError,match="binding label"):
        check_program(program)


def test_aicl_02_block_bindings_are_lexically_scoped():
    from aicl.semantics import check_program
    program=parse_module("""aicl 0.2
f invalid(x:i64)->i64 !pure = { let hidden:i64 = x; hidden }
f outside()->i64 !pure = hidden
""")
    with pytest.raises(AICLError,match="Unknown value 'hidden'"):
        check_program(program)


def test_block_expression_is_rejected_in_aicl_01():
    with pytest.raises(AICLError,match="Block expressions require AICL 0.2"):
        parse_module("""aicl 0.1
f choose(x:i64)->i64 !pure = { let y:i64 = x; y }
""")



def test_aicl_02_list_literals_and_indexing():
    program=parse_module("""aicl 0.2
f first()->i64 !pure = [10,20,30][0]
f middle()->i64 !pure = [10,20,30][1]
f nested()->i64 !pure = [[1,2],[3,4]][1][0]
f choose(flag:bool)->List[i64] !pure = if flag {[1,2]} else {[3,4]}
""")
    assert run_function(program,"first",[])==10
    assert run_function(program,"middle",[])==20
    assert run_function(program,"nested",[])==3
    assert run_function(program,"choose",[True])==[1,2]


def test_list_literal_requires_homogeneous_items_and_i64_index():
    from aicl.semantics import check_program
    with pytest.raises(AICLError,match="list literal items"):
        check_program(parse_module('aicl 0.2\nf bad()->List[i64] !pure = [1,"two"]\n'))
    with pytest.raises(AICLError,match="list index"):
        check_program(parse_module('aicl 0.2\nf bad(xs:List[i64])->i64 !pure = xs[true]\n'))


def test_list_literal_and_indexing_are_version_gated():
    with pytest.raises(AICLError,match="require AICL 0.2"):
        parse_module("aicl 0.1\nf first()->i64 !pure = [1,2][0]\n")


def test_list_indexing_has_defined_bounds_and_rejects_negative_indices():
    program=parse_module("aicl 0.2\nf at(xs:List[i64],i:i64)->i64 !pure = xs[i]\n")
    with pytest.raises(AICLError,match="out of bounds"):
        run_function(program,"at",[[1,2],2])
    with pytest.raises(AICLError,match="out of bounds"):
        run_function(program,"at",[[1,2],-1])
