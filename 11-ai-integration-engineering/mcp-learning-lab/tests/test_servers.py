import pytest
from fastmcp.exceptions import ToolError
from conftest import call, load_server, with_client, value


# ---------- 01 calculator ----------
@pytest.fixture(scope="module")
def calc():
    return load_server("01_calculator/calc_server.py")


def test_calculator_basic(calc):
    assert call(calc, "add", {"a": 2, "b": 3}) == 5
    assert call(calc, "subtract", {"a": 2, "b": 3}) == -1
    assert call(calc, "multiply", {"a": 4, "b": 2.5}) == 10
    assert call(calc, "divide", {"a": 1, "b": 4}) == 0.25


def test_calculator_divide_by_zero_is_a_tool_error(calc):
    with pytest.raises(ToolError, match="Division by zero"):
        call(calc, "divide", {"a": 1, "b": 0})


# ---------- 02 primitives ----------
@pytest.fixture()
def notes():
    return load_server("02_primitives_notes/notes_server.py")


def test_notes_tool_resource_and_prompt(notes):
    call(notes, "add_note", {"title": "t1", "text": "hello usb-c"})
    assert call(notes, "search_notes", {"keyword": "USB"}) == ["t1"]

    async def scenario(c):
        res = (await c.read_resource("notes://t1"))[0].text
        prompt = (await c.get_prompt("summarize_note", {"title": "t1"})).messages[0].content.text
        templates = [t.uriTemplate for t in await c.list_resource_templates()]
        return res, prompt, templates

    res, prompt, templates = with_client(notes, scenario)
    assert res == "hello usb-c"
    assert "hello usb-c" in prompt
    assert "notes://{title}" in templates


# ---------- 06 fintech auth middleware ----------
@pytest.fixture(scope="module")
def fin():
    return load_server("06_fintech_auth_middleware/fintech_server.py")


def test_fintech_rejects_invalid_key(fin):
    out = call(fin, "get_exchange_rate", {"base": "USD", "target": "INR", "api_key": "bad"})
    assert out == {"error": "Unauthorized", "code": 401}
    assert call(fin, "convert_currency", {"amount": 1, "base": "USD", "target": "EUR"}) == {"error": "Unauthorized", "code": 401}


def test_fintech_valid_key_and_math(fin):
    out = call(fin, "convert_currency", {"amount": 100, "base": "USD", "target": "INR", "api_key": "fin-key-123"})
    assert out["converted"] == 8320.0
    assert call(fin, "get_market_summary", {"ticker": "aapl", "api_key": "fin-key-123"})["ticker"] == "AAPL"


def test_fintech_audit_log_never_stores_raw_key(fin):
    from pathlib import Path
    call(fin, "get_exchange_rate", {"base": "USD", "target": "EUR", "api_key": "super-secret-key"})
    text = (Path(fin.__file__).parent / "fintech_audit.log").read_text()
    assert "DENIED" in text and "key_hash=" in text
    assert "super-secret-key" not in text


# ---------- 07 healthcare ----------
@pytest.fixture(scope="module")
def health():
    return load_server("07_healthcare_pipeline/healthcare_server.py")


@pytest.mark.parametrize("pid,expected", [("P001", "Normal"), ("P002", "Warning"), ("P003", "Critical")])
def test_healthcare_overall_status(health, pid, expected):
    assert call(health, "flag_abnormal_vitals", {"patient_id": pid})["overall"] == expected


def test_healthcare_critical_flags_and_followup(health):
    flags = call(health, "flag_abnormal_vitals", {"patient_id": "P003"})["flags"]
    assert {"SpO2", "Heart rate", "Blood pressure", "Temperature"} == {f["parameter"] for f in flags}
    assert call(health, "schedule_followup", {"patient_id": "P003", "urgency": "emergency"})["location"].startswith("Emergency")
    assert "error" in call(health, "schedule_followup", {"patient_id": "P003", "urgency": "whenever"})


def test_healthcare_unknown_patient(health):
    assert "error" in call(health, "get_patient_vitals", {"patient_id": "NOPE"})


# ---------- 08 stateful e-learning ----------
@pytest.fixture()
def edu():
    return load_server("08_stateful_elearning/elearning_server.py")


def test_elearning_full_session_keeps_state(edu):
    async def scenario(c):
        sid = value(await c.call_tool("start_session", {"student_id": "s1", "topic": "python"}))["session_id"]
        for _ in range(3):
            q = value(await c.call_tool("ask_question", {"session_id": sid}))
            assert "correct" not in q            # answer must never leak to the client
            await c.call_tool("submit_answer", {"session_id": sid, "answer": "B"})
        return value(await c.call_tool("end_session", {"session_id": sid})), sid

    summary, sid = with_client(edu, scenario)
    assert summary["total_questions"] == 3 and summary["score"] == 3 and summary["percentage"] == 100.0
    assert "error" in call(edu, "ask_question", {"session_id": sid})      # session removed after end


def test_elearning_submit_without_question(edu):
    sid = call(edu, "start_session", {"student_id": "s", "topic": "x"})["session_id"]
    assert "error" in call(edu, "submit_answer", {"session_id": sid, "answer": "A"})


# ---------- 09 supply chain ----------
@pytest.fixture(scope="module")
def sc():
    return load_server("09_supply_chain_multi_agent/supply_chain_server.py")


def test_supply_chain_business_rules(sc):
    suppliers = ["Apex Components Ltd", "Nordic Packaging AB", "Delta Raw Materials Co"]
    risky = [s for s in suppliers if call(sc, "fetch_supplier_risk", {"supplier_name": s})["risk_score"] > 70]
    low = [k for k in ("SKU-1001", "SKU-2002", "SKU-3003") if call(sc, "check_inventory_levels", {"product_sku": k})["below_reorder_point"]]
    late = [s for s in ("SHP-9001", "SHP-9002", "SHP-9003") if call(sc, "get_logistics_status", {"shipment_id": s})["delayed"]]
    assert risky == ["Apex Components Ltd", "Delta Raw Materials Co"]
    assert low == ["SKU-1001", "SKU-3003"]
    assert late == ["SHP-9001", "SHP-9003"]


def test_supply_chain_unknown_ids_and_brief(sc):
    assert "error" in call(sc, "fetch_supplier_risk", {"supplier_name": "nobody"})
    assert "error" in call(sc, "check_inventory_levels", {"product_sku": "X"})
    assert isinstance(call(sc, "generate_executive_brief", {"data_dict": {"risk": "x"}}), str)
