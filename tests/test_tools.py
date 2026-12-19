from schema_sieve import prune_tools
from schema_sieve.tools.schema_index import index_schema


def test_index_formats():
    wrapped = {"type": "function", "function": {"name": "find_invoice", "description": "Find invoice", "parameters": {"properties": {"invoice_id": {"description": "Invoice number"}}}}}
    assert "invoice_id" in index_schema(wrapped)["parameters"]
    assert "invoice" in index_schema({"name": "billing", "input_schema": {"properties": {"invoice": {"description": "amount"}}}})["parameters"]


def test_ranking_boost_ties_and_short_list():
    tools = [{"name": name, "description": desc} for name, desc in [("z", "weather"), ("b", "invoice"), ("a", "invoice")]]
    assert [t["name"] for t in prune_tools(tools, "invoice", 2)] == ["a", "b"]
    assert prune_tools(tools, "invoice", 3) == tools
    assert prune_tools(tools, "", 1, recent_tools=["z"])[0]["name"] == "z"
