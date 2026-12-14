import requests
from pydantic import BaseModel, ValidationError

URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"

RULES = """You help a plant operator. The source is a procedure.
If it is about the alert, list every one of its numbered steps in order.
For each step give the instruction, the source number, and a quote copied
exactly from the source. If it is about a different problem, return an
empty list of steps. Reply in JSON."""


class Step(BaseModel):
    instruction: str
    source: int
    quote: str


class Answer(BaseModel):
    steps: list[Step]


def refusal(reason):
    return {"covered": False, "steps": [], "reason": reason}


def clean(text):
    return " ".join(text.lower().split())


def generate(alert, passages):
    if not passages:
        return refusal("No relevant procedure was found.")

    best = max(p["score"] for p in passages)
    chosen = [p for p in passages if p["score"] >= best - 0.05]
    sources = "\n\n".join(f"[{i}] {p['text']}" for i, p in enumerate(chosen, 1))
    body = {
        "model": MODEL,
        "stream": False,
        "format": Answer.model_json_schema(),
        "options": {"temperature": 0},
        "messages": [
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"Alert: {alert}\n\nSources:\n{sources}"},
        ],
    }
    try:
        response = requests.post(URL, json=body, timeout=180)
        response.raise_for_status()
        answer = Answer.model_validate_json(response.json()["message"]["content"])
    except (requests.RequestException, ValidationError, KeyError, ValueError):
        return refusal("The language model did not return a usable answer.")

    if not answer.steps:
        return refusal("The procedures do not cover this alert.")

    steps = []
    for step in answer.steps:
        if not 1 <= step.source <= len(chosen):
            return refusal("The answer cited a source that does not exist.")
        passage = chosen[step.source - 1]
        quote = clean(step.quote)
        if len(quote.split()) < 3 or quote not in clean(passage["text"]):
            return refusal("A step could not be verified against the manual.")
        steps.append({"instruction": step.instruction, "quote": step.quote,
                      "file": passage["file"], "page": passage["page"]})
    return {"covered": True, "steps": steps, "reason": ""}