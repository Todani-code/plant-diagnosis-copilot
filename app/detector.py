import random
from collections import defaultdict, deque

import numpy as np
from sklearn.ensemble import IsolationForest

from app.config import SENSORS
from simulator.simulate import normal_reading

WINDOW, HORIZON, COOLDOWN = 30, 60, 300


class Detector:
    def __init__(self):
        rng = random.Random(42)
        train = [list(normal_reading(rng).values()) for _ in range(2000)]
        self.model = IsolationForest(contamination=0.01, random_state=42).fit(train)
        self.history = defaultdict(lambda: deque(maxlen=WINDOW))
        self.count = defaultdict(int)
        self.last_raised = {}

    def process(self, equipment, reading):
        row = [reading[name] for name in SENSORS]
        window = self.history[equipment]
        window.append(row)
        self.count[equipment] += 1
        data = np.array(window)
        found = []

        for i, (name, (low, _, high, sd)) in enumerate(SENSORS.items()):
            value = row[i]
            label = name.title()
            if value > high or value < low:
                word = "High" if value > high else "Low"
                found.append((f"{word} {label}", name, "critical", value,
                              f"{name} is {value:.2f}, outside {low} to {high}"))
            elif len(window) == WINDOW:
                slope, intercept = np.polyfit(np.arange(WINDOW), data[:, i], 1)
                if abs(slope) * WINDOW < 3 * sd:
                    continue
                fitted = slope * (WINDOW - 1) + intercept
                limit = high if slope > 0 else low
                steps = (limit - fitted) / slope
                if 0 <= steps <= HORIZON:
                    word = "Rising" if slope > 0 else "Falling"
                    found.append((f"{word} {label} Trend", name, "warning", value,
                                  f"limit {limit} expected in about {steps:.0f} samples"))

        if not found and len(window) >= 5:
            if all(self.model.predict(data[-5:]) == -1):
                found.append(("Unusual Operating Pattern", "multivariate", "warning",
                              0.0, "five consecutive unusual readings"))

        alerts = []
        for title, sensor, severity, value, message in found:
            key = (equipment, title)
            now = self.count[equipment]
            if now - self.last_raised.get(key, -COOLDOWN) >= COOLDOWN:
                self.last_raised[key] = now
                alerts.append(dict(equipment=equipment, title=title, sensor=sensor,
                                   severity=severity, value=float(value), message=message))
        return alerts