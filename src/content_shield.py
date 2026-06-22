import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List

@dataclass
class Metric:
    trial_signups: int
    paid_conversions: int
    average_risk_score: float

class ContentShield:
    def __init__(self):
        self.metrics = {}

    def update_metrics(self, month: str, trial_signups: int, paid_conversions: int, average_risk_score: float):
        self.metrics[month] = Metric(trial_signups, paid_conversions, average_risk_score)

    def get_metrics(self, month: str):
        return self.metrics.get(month)

    def refresh_metrics(self, data: List[dict]):
        for metric in data:
            month = metric['month']
            trial_signups = metric['trial_signups']
            paid_conversions = metric['paid_conversions']
            average_risk_score = metric['average_risk_score']
            self.update_metrics(month, trial_signups, paid_conversions, average_risk_score)

    def get_dashboard_metrics(self):
        return list(self.metrics.values())
