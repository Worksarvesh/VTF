"""
PMS (Police Management System) Connector for Voice-to-FIR System.
Converts official FORM-IF1 Section 173 BNSS data into exact PMS CaseRecord schema:
- Matches C:\PMS-App\backend\apps\cases\models.py
- Zero backend edits required in PMS
"""

import uuid
import datetime
import json
import re

def parse_iso_datetime(date_str: str) -> str:
    if not date_str:
        return datetime.datetime.now().isoformat()
    m = re.search(r'(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})', date_str)
    if m:
        d, mon, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        tm = re.search(r'(\d{1,2}):(\d{2})', date_str)
        hour, minute = (int(tm.group(1)), int(tm.group(2))) if tm else (12, 0)
        try:
            dt = datetime.datetime(y, mon, d, hour, minute)
            return dt.isoformat()
        except Exception:
            pass
    return datetime.datetime.now().isoformat()

def determine_pms_priority(selected_sections: list) -> str:
    sections_text = " ".join([str(s) for s in selected_sections]).lower()
    if any(k in sections_text for k in ["304", "snatching", "103", "murder", "64", "rape", "310", "dacoity"]):
        return "Critical"
    if any(k in sections_text for k in ["303", "theft", "115", "hurt", "117", "grievous"]):
        return "High"
    return "Medium"

def convert_fir_to_pms_case(docket: dict) -> dict:
    fir_fields = docket.get("fir_fields", {})
    investigation = docket.get("investigation", {})
    selected_sections = docket.get("selected_sections", [])

    ps_name = fir_fields.get("policeStation") or fir_fields.get("district") or "Maharashtra Police"
    fir_no = fir_fields.get("firNo") or f"FIR-{datetime.datetime.now().strftime('%Y%m%d-%H%M')}"
    year = fir_fields.get("year") or str(datetime.datetime.now().year)
    full_case_no = f"{fir_no}/{year}" if "/" not in fir_no else fir_no

    sec_summary = ", ".join(selected_sections[:3]) if selected_sections else (fir_fields.get("actsAndSections") or "Section 173 BNSS")
    title = f"FIR {full_case_no}: {sec_summary}"

    complainant = fir_fields.get("complainantName") or "Complainant"
    if fir_fields.get("phone"):
        complainant += f" ({fir_fields.get('phone')})"

    accused = fir_fields.get("accusedName") or "Unknown Accused (अज्ञात इसम)"
    location = fir_fields.get("placeOfOccurrence") or ""
    description = fir_fields.get("firContents") or ""

    incident_date_raw = fir_fields.get("dateOfOccurrence") or ""
    incident_date_iso = parse_iso_datetime(incident_date_raw)

    io_name = investigation.get("io_name") or "Investigating Officer"
    io_rank = investigation.get("io_rank") or ""
    if io_rank:
        io_name = f"{io_rank} {io_name}".strip()

    priority = determine_pms_priority(selected_sections)

    pms_record = {
        "id": str(uuid.uuid4()),
        "module_key": "bnss",
        "title": title,
        "case_number": full_case_no,
        "description": description,
        "complainant": complainant,
        "accused": accused,
        "location": location,
        "incident_date": incident_date_iso,
        "priority": priority,
        "status": "Pending",
        "assigned_officer": io_name,
        "assigned_officer_uid": None,
        "sub_category": "FORM-IF1 Section 173 BNSS",
        "created_by": "Voice-to-FIR System",
        "station_name": ps_name,
        "extra_fields": {
            "source": "Voice-to-FIR AI Workstation",
            "statutory_act": "Bharatiya Nagarik Suraksha Sanhita (BNSS) 2023",
            "form_type": "FORM-IF1 (Integrated Form 1)",
            "selected_sections": selected_sections,
            "fir_fields": fir_fields,
            "investigation_docket": investigation,
            "metadata": docket.get("metadata", {})
        }
    }
    return pms_record

def export_pms_case_json(docket: dict, indent: int = 2) -> str:
    pms_dict = convert_fir_to_pms_case(docket)
    return json.dumps(pms_dict, ensure_ascii=False, indent=indent)
