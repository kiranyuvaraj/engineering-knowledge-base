"""Healthcare EHR demo. SIMULATED data and thresholds for learning only - NOT medical advice."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))   # shared helpers
import json
from datetime import datetime, timedelta
from fastmcp import FastMCP
from llm_utils import ask_llm

mcp = FastMCP("Healthcare-EHR")

# Mocked EHR data
VITALS = {
    "P001": {"name": "Asha Rao",   "age": 34, "bp_sys": 118, "bp_dia": 76,  "hr": 72,  "spo2": 98, "temp_c": 36.8},
    "P002": {"name": "Ravi Kumar", "age": 58, "bp_sys": 148, "bp_dia": 94,  "hr": 104, "spo2": 94, "temp_c": 37.9},
    "P003": {"name": "Meera Iyer", "age": 71, "bp_sys": 182, "bp_dia": 115, "hr": 132, "spo2": 88, "temp_c": 39.6},
}


def _vitals_or_error(pid):
    return VITALS.get(pid)


@mcp.tool
def get_patient_vitals(patient_id: str) -> dict:
    """Return mocked vitals (BP, HR, SpO2, Temperature) for a patient."""
    v = _vitals_or_error(patient_id)
    if not v:
        return {"error": f"Patient {patient_id} not found"}
    return {"patient_id": patient_id, "name": v["name"], "age": v["age"],
            "bp": f"{v['bp_sys']}/{v['bp_dia']} mmHg", "bp_sys": v["bp_sys"], "bp_dia": v["bp_dia"],
            "hr": v["hr"], "spo2": v["spo2"], "temp_c": v["temp_c"]}


@mcp.tool
def flag_abnormal_vitals(patient_id: str) -> dict:
    """Check vitals against clinical thresholds; return flagged parameters with severity (Warning/Critical)."""
    v = _vitals_or_error(patient_id)
    if not v:
        return {"error": f"Patient {patient_id} not found"}
    flags = []

    def add(param, value, severity, note):
        flags.append({"parameter": param, "value": value, "severity": severity, "note": note})

    s, d = v["bp_sys"], v["bp_dia"]
    if s >= 180 or d >= 110 or s < 90:
        add("Blood pressure", f"{s}/{d}", "Critical", "Hypertensive crisis range" if s >= 180 or d >= 110 else "Hypotension")
    elif s >= 140 or d >= 90 or s < 100:
        add("Blood pressure", f"{s}/{d}", "Warning", "Elevated blood pressure" if s >= 140 or d >= 90 else "Low blood pressure")
    hr = v["hr"]
    if hr > 130 or hr < 40:
        add("Heart rate", hr, "Critical", "Severe tachycardia" if hr > 130 else "Severe bradycardia")
    elif hr > 100 or hr < 60:
        add("Heart rate", hr, "Warning", "Tachycardia" if hr > 100 else "Bradycardia")
    sp = v["spo2"]
    if sp < 90:
        add("SpO2", sp, "Critical", "Severe hypoxaemia")
    elif sp < 95:
        add("SpO2", sp, "Warning", "Mild hypoxaemia")
    t = v["temp_c"]
    if t >= 39.5 or t < 35.0:
        add("Temperature", t, "Critical", "High fever" if t >= 39.5 else "Hypothermia")
    elif t >= 38.0 or t < 36.0:
        add("Temperature", t, "Warning", "Fever" if t >= 38.0 else "Low temperature")

    overall = "Critical" if any(f["severity"] == "Critical" for f in flags) else ("Warning" if flags else "Normal")
    return {"patient_id": patient_id, "overall": overall, "flags": flags}


@mcp.tool
def generate_clinical_note(patient_id: str, findings: list[dict]) -> str:
    """Use an LLM to generate a SOAP-format clinical note from the findings."""
    v = _vitals_or_error(patient_id)
    if not v:
        return f"Patient {patient_id} not found"
    vit = (f"BP {v['bp_sys']}/{v['bp_dia']} mmHg, HR {v['hr']} bpm, SpO2 {v['spo2']}%, Temp {v['temp_c']} C")
    flagged = "; ".join(f"{f['parameter']} {f['value']} ({f['severity']}: {f['note']})" for f in findings) or "No abnormal findings"
    fallback = (f"SOAP NOTE (template - LLM unavailable)\n"
                f"S: Patient {v['name']}, {v['age']}y. Symptoms not recorded in this simulation.\n"
                f"O: {vit}. Flags: {flagged}.\n"
                f"A: {'Abnormal vitals require clinical review.' if findings else 'Vitals within normal limits.'}\n"
                f"P: {'Clinician review and follow-up as per urgency.' if findings else 'Routine follow-up.'}")
    prompt = (f"Write a concise SOAP-format clinical note (Subjective, Objective, Assessment, Plan) for:\n"
              f"Patient: {v['name']}, age {v['age']}\nVitals: {vit}\nFlagged findings: {flagged}\n"
              "Do not invent symptoms or diagnoses that are not supported by the data; write 'not recorded' where needed. "
              "Keep it under 150 words.")
    return ask_llm(prompt, system="You are a clinical documentation assistant.", fallback=fallback)


@mcp.tool
def schedule_followup(patient_id: str, urgency: str) -> dict:
    """Return a simulated appointment slot. urgency: routine | urgent | emergency."""
    urgency = urgency.lower()
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    if urgency == "emergency":
        slot, where = now + timedelta(hours=1), "Emergency Department - immediate review"
    elif urgency == "urgent":
        slot, where = (now + timedelta(days=1)).replace(hour=10), "Cardio-Medicine Clinic"
    elif urgency == "routine":
        slot, where = (now + timedelta(days=14)).replace(hour=11), "General OPD"
    else:
        return {"error": "urgency must be one of: routine, urgent, emergency"}
    return {"patient_id": patient_id, "urgency": urgency, "appointment": slot.strftime("%Y-%m-%d %H:%M"), "location": where}


if __name__ == "__main__":
    mcp.run()