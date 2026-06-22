from content_shield import ContentShield, Metric
import pytest

def test_update_metrics():
    shield = ContentShield()
    shield.update_metrics('2022-01', 10, 5, 0.5)
    metric = shield.get_metrics('2022-01')
    assert metric.trial_signups == 10
    assert metric.paid_conversions == 5
    assert metric.average_risk_score == 0.5

def test_refresh_metrics():
    shield = ContentShield()
    data = [
        {'month': '2022-01', 'trial_signups': 10, 'paid_conversions': 5, 'average_risk_score': 0.5},
        {'month': '2022-02', 'trial_signups': 15, 'paid_conversions': 10, 'average_risk_score': 0.7}
    ]
    shield.refresh_metrics(data)
    metrics = shield.get_dashboard_metrics()
    assert len(metrics) == 2
    assert metrics[0].trial_signups == 10
    assert metrics[0].paid_conversions == 5
    assert metrics[0].average_risk_score == 0.5
    assert metrics[1].trial_signups == 15
    assert metrics[1].paid_conversions == 10
    assert metrics[1].average_risk_score == 0.7

def test_get_dashboard_metrics():
    shield = ContentShield()
    shield.update_metrics('2022-01', 10, 5, 0.5)
    shield.update_metrics('2022-02', 15, 10, 0.7)
    metrics = shield.get_dashboard_metrics()
    assert len(metrics) == 2
    assert metrics[0].trial_signups == 10
    assert metrics[0].paid_conversions == 5
    assert metrics[0].average_risk_score == 0.5
    assert metrics[1].trial_signups == 15
    assert metrics[1].paid_conversions == 10
    assert metrics[1].average_risk_score == 0.7

def test_get_metrics_none():
    shield = ContentShield()
    metric = shield.get_metrics('2022-01')
    assert metric is None
