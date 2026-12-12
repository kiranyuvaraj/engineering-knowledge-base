"""full patient assessment pipeline for 3 mock patients (vitals -> flags -> SOAP note -> follow-up)."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value


URGENCY = {"Normal": "routine", "Warning": "urgent", "Critical": "emergency"}


async def main():
    async with Client(stdio(HERE / "healthcare_server.py")) as c:
        call = lambda tool, args: c.call_tool(tool, args)
        for pid in ["P001", "P002", "P003"]:
            v = value(await call("get_patient_vitals", {"patient_id": pid}))
            flagged = value(await call("flag_abnormal_vitals", {"patient_id": pid}))
            note = value(await call("generate_clinical_note", {"patient_id": pid, "findings": flagged["flags"]}))
            appt = value(await call("schedule_followup", {"patient_id": pid, "urgency": URGENCY[flagged["overall"]]}))
            print("=" * 70)
            print(f"PATIENT {pid}: {v['name']} ({v['age']}y)")
            print(f"Vitals : BP {v['bp']}, HR {v['hr']}, SpO2 {v['spo2']}%, Temp {v['temp_c']} C")
            print(f"Status : {flagged['overall']}")
            for f in flagged["flags"]:
                print(f"   - [{f['severity']}] {f['parameter']} = {f['value']} ({f['note']})")
            print("Clinical note:\n" + note)
            print(f"Follow-up: {appt['appointment']} @ {appt['location']} (urgency: {appt['urgency']})")


asyncio.run(main())
