from app.services.signal_prioritization import SignalPrioritizationService


def test_prioritize_signals_by_score():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "due_today",
            "severity": "medium",
            "message": "You have tasks due today.",
            "source": "tasks",
            "evidence": {
                "tasks_due_today": 2,
            },
            "confidence": 1.0,
        },
        {
            "type": "task_pressure",
            "severity": "high",
            "message": "You have a high number of pending tasks.",
            "source": "tasks",
            "evidence": {
                "pending_tasks": 10,
            },
            "confidence": 1.0,
        },
    ]

    result = service.prioritize(signals)

    assert len(result) == 2

    assert result[0]["type"] == "task_pressure"
    assert result[0]["priority_score"] == 3.0

    assert result[1]["type"] == "due_today"
    assert result[1]["priority_score"] == 2.4


def test_prioritize_empty_signals():
    service = SignalPrioritizationService()

    result = service.prioritize([])

    assert result == []


def test_prioritize_signals_by_confidence():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "confidence": 0.5,
        },
        {
            "type": "due_today",
            "severity": "medium",
            "confidence": 1.0,
        },
    ]

    result = service.prioritize(signals)

    assert len(result) == 2

    assert result[0]["type"] == "due_today"
    assert result[0]["priority_score"] == 2.4

    assert result[1]["type"] == "task_pressure"
    assert result[1]["priority_score"] == 1.5


def test_prioritize_unknown_signal_type_uses_default_weight():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "unknown_signal",
            "severity": "medium",
            "confidence": 1.0,
        }
    ]

    result = service.prioritize(signals)

    assert len(result) == 1
    assert result[0]["priority_score"] == 1.6



def test_prioritize_unknown_severity_uses_default_weight():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "critical",
            "confidence": 1.0,
        }
    ]

    result = service.prioritize(signals)

    assert len(result) == 1
    assert result[0]["priority_score"] == 1.0



def test_prioritize_rounds_score_to_two_decimal_places():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "confidence": 0.8765,
        }
    ]

    result = service.prioritize(signals)

    assert result[0]["priority_score"] == 2.63


def test_prioritize_preserves_original_signal_data():
    service = SignalPrioritizationService()

    signal = {
        "type": "due_today",
        "severity": "medium",
        "message": "You have tasks due today.",
        "source": "tasks",
        "evidence": {
            "tasks_due_today": 3,
        },
        "confidence": 1.0,
    }

    result = service.prioritize([signal])

    assert result[0]["type"] == signal["type"]
    assert result[0]["message"] == signal["message"]
    assert result[0]["source"] == signal["source"]
    assert result[0]["evidence"] == signal["evidence"]
    assert result[0]["confidence"] == signal["confidence"]
    assert "priority_score" in result[0]


def test_prioritize_does_not_modify_original_signals():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "confidence": 1.0,
        }
    ]

    original_signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "confidence": 1.0,
        }
    ]

    service.prioritize(signals)

    assert signals == original_signals
    assert "priority_score" not in signals[0]



def test_prioritize_missing_confidence_defaults_to_one():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
        }
    ]

    result = service.prioritize(signals)

    assert result[0]["priority_score"] == 3.0


def test_prioritize_missing_signal_type_uses_default_weight():
    service = SignalPrioritizationService()

    signals = [
        {
            "severity": "medium",
            "confidence": 1.0,
        }
    ]

    result = service.prioritize(signals)

    assert result[0]["priority_score"] == 1.6


def test_prioritize_missing_severity_defaults_to_low():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "confidence": 1.0,
        }
    ]

    result = service.prioritize(signals)

    assert result[0]["priority_score"] == 1.0


def test_prioritize_equal_scores_preserves_input_order():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "medium",
            "confidence": 1.0,
        },
        {
            "type": "low_goal_progress",
            "severity": "medium",
            "confidence": 1.0,
        },
    ]

    result = service.prioritize(signals)

    assert result[0]["type"] == "task_pressure"
    assert result[1]["type"] == "low_goal_progress"
    assert result[0]["priority_score"] == result[1]["priority_score"]


def test_prioritize_does_not_modify_original_signals():
    service = SignalPrioritizationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "confidence": 1.0,
        }
    ]

    original_signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "confidence": 1.0,
        }
    ]

    service.prioritize(signals)

    assert signals == original_signals
    assert "priority_score" not in signals[0]


def test_prioritize_handles_signal_with_all_fields_missing():
    service = SignalPrioritizationService()

    result = service.prioritize([{}])

    assert len(result) == 1
    assert result[0]["priority_score"] == 0.8
