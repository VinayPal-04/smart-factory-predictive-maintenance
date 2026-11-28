"""
Synthetic sensor data generator — mimics NASA C-MAPSS turbofan dataset format.
Sensors drift linearly from nominal values as cycle count increases (simulating wear).
"""

import random

# All 14 sensors + 3 operational settings used in C-MAPSS
SENSOR_COLS = [
    "op_setting_1", "op_setting_2", "op_setting_3",
    "sensor_1",  "sensor_2",  "sensor_3",  "sensor_4",
    "sensor_5",  "sensor_6",  "sensor_7",  "sensor_8",
    "sensor_9",  "sensor_10", "sensor_11", "sensor_12",
    "sensor_13", "sensor_14",
]

# Nominal (healthy/brand-new engine) baseline sensor values
BASE_VALUES: dict[str, float] = {
    "op_setting_1": 0.0,     "op_setting_2": 0.0,     "op_setting_3": 100.0,
    "sensor_1":  518.67,   "sensor_2":  643.02,   "sensor_3":  1585.0,
    "sensor_4":  1400.0,   "sensor_5":   14.62,   "sensor_6":    21.61,
    "sensor_7":  554.36,   "sensor_8":  2388.0,   "sensor_9":  9046.0,
    "sensor_10":   1.30,   "sensor_11":   47.47,  "sensor_12":  521.66,
    "sensor_13": 2388.0,   "sensor_14": 8138.0,
}

# Per-cycle drift rate: positive = rises with age, negative = falls with age
DRIFT_RATE: dict[str, float] = {
    "sensor_2":   0.04,   # fan inlet temperature rises
    "sensor_3":   0.18,   # HPC outlet temperature rises
    "sensor_4":   0.12,   # LPT outlet temperature rises
    "sensor_9":   0.80,   # physical fan speed drifts up
    "sensor_11":  0.025,  # corrected fan speed
    "sensor_12": -0.04,   # bleed enthalpy drops
    "sensor_14": -0.90,   # corrected fan speed (different metric) drops
}


def _engine_lifetime(engine_id: int) -> int:
    """Randomised max cycle count, seeded by engine_id for reproducibility."""
    random.seed(engine_id * 13)
    return random.randint(150, 360)


def generate_sensor_reading(engine_id: int, cycle: int) -> dict[str, float]:
    """
    Return one row of sensor readings for (engine_id, cycle).
    Adds Gaussian noise on top of linear drift for realism.
    """
    # Seed by (engine, cycle) so the same call always returns the same values
    random.seed(engine_id * 1000 + cycle)

    reading: dict[str, float] = {}
    for col in SENSOR_COLS:
        base  = BASE_VALUES[col]
        drift = DRIFT_RATE.get(col, 0.0) * cycle
        noise = random.gauss(0, max(abs(base) * 0.0008, 0.05))
        reading[col] = round(base + drift + noise, 4)

    return reading
