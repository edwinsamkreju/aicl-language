from __future__ import annotations

import json
from pathlib import Path

from aicl.cli import main
from aicl.ir import ir_document
from aicl.syntax import parse_module


def test_compact_ir_is_semantically_identical_to_pretty_ir(capsys):
    assert main(["ir", "examples/clamp.aicl"]) == 0
    pretty = json.loads(capsys.readouterr().out)
    assert main(["ir", "examples/clamp.aicl", "--compact"]) == 0
    compact_text = capsys.readouterr().out
    compact = json.loads(compact_text)
    assert compact == pretty
    assert len(compact_text) < len(json.dumps(pretty, indent=2, ensure_ascii=False, sort_keys=True) + "\\n")


def test_hash_only_matches_canonical_ir_document(capsys):
    program = parse_module(Path("examples/clamp.aicl").read_text(encoding="utf-8"))
    expected = ir_document(program)["module_hash"]
    assert main(["ir", "examples/clamp.aicl", "--hash-only"]) == 0
    assert capsys.readouterr().out.strip() == expected


def test_ir_contract_schema_is_versioned_and_strict():
    schema = json.loads(Path("spec/aicl-ir-0.1.schema.json").read_text(encoding="utf-8"))
    assert schema["properties"]["ir"]["properties"]["schema"]["const"] == "aicl-ir/0.1"
    assert schema["additionalProperties"] is False
    assert schema["properties"]["module_hash"]["pattern"] == "^sha256:[0-9a-f]{64}$"


def test_aicl_02_ir_uses_its_own_schema_and_if_node():
    source = "aicl 0.2\nf choose(x:i64)->i64 !pure = if x > 0 {x} else {0}\n"
    document = ir_document(parse_module(source))
    assert document["ir"]["schema"] == "aicl-ir/0.2"
    assert document["ir"]["module_version"] == "0.2"
    assert document["ir"]["functions"][0]["body"]["op"] == "if"
    assert document["ir"]["functions"][0]["body"]["children"][0]["id"] == "n:choose:body/condition"
    schema = json.loads(Path("spec/aicl-ir-0.2.schema.json").read_text(encoding="utf-8"))
    assert schema["properties"]["ir"]["properties"]["schema"]["const"] == "aicl-ir/0.2"
    assert "if" in schema["$defs"]["node"]["properties"]["op"]["enum"]


def test_aicl_02_ir_schema_accepts_block_and_let_nodes():
    source = """aicl 0.2
f calculate(x:i64)->i64 !pure = { let doubled:i64 = x * 2; doubled + 1 }
"""
    document = ir_document(parse_module(source))
    body = document["ir"]["functions"][0]["body"]
    assert body["op"] == "block"
    assert body["children"][0]["op"] == "let"
    assert body["children"][0]["value"] == {"name": "doubled", "type": "i64"}
    schema = json.loads(Path("spec/aicl-ir-0.2.schema.json").read_text(encoding="utf-8"))
    allowed = schema["$defs"]["node"]["properties"]["op"]["enum"]
    assert {"block", "let"} <= set(allowed)



def test_aicl_02_ir_schema_includes_list_and_index_nodes():
    source="aicl 0.2\nf item(xs:List[i64],i:i64)->i64 !pure = xs[i]\nf values()->List[i64] !pure = [1,2,3]\n"
    document=ir_document(parse_module(source))
    functions={item["name"]:item for item in document["ir"]["functions"]}
    assert functions["item"]["body"]["op"]=="index"
    assert functions["values"]["body"]["op"]=="list"
    schema=json.loads(Path("spec/aicl-ir-0.2.schema.json").read_text(encoding="utf-8"))
    allowed=set(schema["$defs"]["node"]["properties"]["op"]["enum"])
    assert {"list","index"} <= allowed
