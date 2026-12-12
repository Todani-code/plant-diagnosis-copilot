import argparse
import random
import time

import requests

from app.config import SENSORS


def normal_reading(rng=random):
    return {name: rng.gauss(mean, sd) for name, (_, mean, _, sd) in SENSORS.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--equipment", default="Reactor B")
    parser.add_argument("--fault", choices=["none", "pressure"], default="pressure")
    args = parser.parse_args()
    step = 0
    while True:
        reading = normal_reading()
        if args.fault == "pressure" and step > 60:
            reading["pressure"] += min(0.02 * (step - 60), 2.0)
        requests.post("http://127.0.0.1:8000/readings",
                      json={"equipment": args.equipment, **reading}, timeout=5)
        step += 1
        time.sleep(0.2)


if __name__ == "__main__":
    main()