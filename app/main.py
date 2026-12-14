import json
from collections import defaultdict, deque
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.db import Alert, QueryLog, Session, SignOff
from app.detector import Detector
from app.generator import generate
from app.rag import ManualIndex

app = FastAPI(title="Plant Diagnosis Copilot")
detector, manuals = Detector(), ManualIndex()
recent = defaultdict(lambda: deque(maxlen=200))


class Reading(BaseModel):
    equipment: str
    temperature: float
    pressure: float
    flow: float


class Question(BaseModel):
    operator: str = Field(min_length=1)
    question: str = ""


class Decision(BaseModel):
    operator: str = Field(min_length=1)
    action: Literal["acknowledged", "resolved", "false_alarm"]
    comment: str = ""


def get_alert(session, alert_id):
    alert = session.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(404, "Alert not found")
    return alert


@app.post("/readings")
async def add_reading(r: Reading):
    values = r.model_dump(exclude={"equipment"})
    recent[r.equipment].append(values)
    with Session() as s:
        alerts = [Alert(**a) for a in detector.process(r.equipment, values)]
        s.add_all(alerts)
        s.commit()
        return [a.as_dict() for a in alerts]


@app.get("/readings/{equipment}")
async def get_readings(equipment: str):
    return list(recent.get(equipment, []))


@app.get("/alerts")
def list_alerts():
    with Session() as s:
        rows = s.scalars(select(Alert).order_by(Alert.id.desc()).limit(50))
        return [a.as_dict() for a in rows]


@app.post("/alerts/{alert_id}/guidance")
def guidance(alert_id: int, q: Question):
    with Session() as s:
        alert = get_alert(s, alert_id)
        query = f"{alert.title} {alert.equipment} {q.question}"
        passages = manuals.search(query)
        cites = [{"file": p["file"], "page": p["page"]} for p in passages]
        s.add(QueryLog(alert_id=alert_id, operator=q.operator,
                       question=query, citations=json.dumps(cites)))
        s.commit()
        return {"passages": passages, "answer": generate(query, passages)}


@app.post("/alerts/{alert_id}/signoff")
def signoff(alert_id: int, d: Decision):
    with Session() as s:
        get_alert(s, alert_id)
        row = SignOff(alert_id=alert_id, **d.model_dump())
        s.add(row)
        s.commit()
        return row.as_dict()


@app.get("/audit")
def audit():
    with Session() as s:
        return {"queries": [q.as_dict() for q in s.scalars(select(QueryLog))],
                "signoffs": [x.as_dict() for x in s.scalars(select(SignOff))]}