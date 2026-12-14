from pathlib import Path

import numpy as np
from sklearn.ensemble import IsolationForest

FOLDER = Path("data/tep")
ONSET = 160          # faulty test files: rows before this are normal
MINUTES = 3          # sampling interval
CONSECUTIVE = 3      # flagged samples in a row needed to raise an alarm


def load(name):
    data = np.loadtxt(FOLDER / name)
    return data if data.shape[1] == 52 else data.T   # d00.dat is stored sideways


def alarms(flags):
    run, result = 0, []
    for flag in flags:
        run = run + 1 if flag else 0
        result.append(run >= CONSECUTIVE)
    return np.array(result)


model = IsolationForest(n_estimators=200, contamination=0.01, random_state=42)
model.fit(load("d00.dat"))

normal = alarms(model.predict(load("d00_te.dat")) == -1)
print(f"False-alarm rate on normal test run: {normal.mean():.1%}\n")

print("fault  first alarm (min)  detection rate  false alarms before fault")
for fault in range(1, 22):
    flagged = alarms(model.predict(load(f"d{fault:02d}_te.dat")) == -1)
    before, after = flagged[:ONSET], flagged[ONSET:]
    delay = str(int(after.argmax()) * MINUTES) if after.any() else "-"
    print(f"{fault:>5}  {delay:>17}  {after.mean():>14.1%}  {before.mean():>25.1%}")