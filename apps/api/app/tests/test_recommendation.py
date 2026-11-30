from app.services.recommendation import RecommendationService


def test_generate_task_pressure_recommendation():
    service = RecommendationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "message": "You have a high number of pending tasks.",
            "source": "tasks",
            "evidence": {
                "pending_tasks": 10,
            },
            "confidence": 1.0,
            "priority_score": 3.0,
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1

    recommendation = result[0]

    assert recommendation["type"] == "task_management"
    assert recommendation["title"] == "Reduce your pending task load"
    assert recommendation["source_signal"] == "task_pressure"
    assert recommendation["priority"] == 3.0
    assert "pending tasks" in recommendation["message"]


def test_generate_multiple_recommendations():
    service = RecommendationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "message": "You have a high number of pending tasks.",
            "source": "tasks",
            "evidence": {
                "pending_tasks": 10,
            },
            "confidence": 1.0,
            "priority_score": 3.0,
        },
        {
            "type": "low_goal_progress",
            "severity": "medium",
            "message": "Your active goals have relatively low progress.",
            "source": "goals",
            "evidence": {
                "active_goals": 2,
                "average_progress": 20,
            },
            "confidence": 1.0,
            "priority_score": 2.0,
        },
    ]

    result = service.generate(signals)

    assert len(result) == 2

    assert result[0]["source_signal"] == "task_pressure"
    assert result[1]["source_signal"] == "low_goal_progress"


def test_generate_empty_recommendations():
    service = RecommendationService()

    result = service.generate([])

    assert result == []



def test_task_pressure_recommendation_uses_pending_task_count():
    service = RecommendationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "message": "You have a high number of pending tasks.",
            "source": "tasks",
            "evidence": {
                "pending_tasks": 10,
            },
            "confidence": 1.0,
            "priority_score": 3.0,
        }
    ]
    result = service.generate(signals)
    assert len(result) == 1
    assert "10" in result[0]["message"]


def test_task_pressure_recommendation_handles_missing_evidence():
    service = RecommendationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "message": "You have a high number of pending tasks.",
            "source": "tasks",
            "confidence": 1.0,
            "priority_score": 3.0,
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1
    assert result[0]["message"] == (
        "Review your pending tasks and focus on the "
        "highest-priority work before adding new tasks."
    )


def test_goal_recommendation_uses_progress_evidence():
    service = RecommendationService()

    signals = [
        {
            "type": "low_goal_progress",
            "severity": "medium",
            "message": "Your active goals have relatively low progress.",
            "source": "goals",
            "evidence": {
                "active_goals": 2,
                "average_progress": 20,
            },
            "confidence": 1.0,
            "priority_score": 2.0,
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1
    assert "2" in result[0]["message"]
    assert "20" in result[0]["message"]

def test_habit_recommendation_uses_consistency_evidence():
    service = RecommendationService()

    signals = [
        {
            "type": "habit_consistency",
            "severity": "medium",
            "message": "Your habit consistency is low.",
            "source": "habits",
            "evidence": {
                "active_habits": 3,
                "consistency_rate": 40,
            },
            "confidence": 1.0,
            "priority_score": 2.0,
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1
    assert "3" in result[0]["message"]
    assert "40" in result[0]["message"]


def test_task_completion_recommendation_uses_completion_evidence():
    service = RecommendationService()

    signals = [
        {
            "type": "task_completion",
            "severity": "medium",
            "message": "Your task completion rate is low.",
            "source": "tasks",
            "evidence": {
                "created_tasks": 10,
                "completion_rate": 40,
            },
            "confidence": 1.0,
            "priority_score": 2.0,
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1
    assert "10" in result[0]["message"]
    assert "40" in result[0]["message"]


def test_due_today_recommendation_uses_task_count_evidence():
    service = RecommendationService()

    signals = [
        {
            "type": "due_today",
            "severity": "medium",
            "message": "You have 3 task(s) due today.",
            "source": "tasks",
            "evidence": {
                "tasks_due_today": 3,
            },
            "confidence": 1.0,
            "priority_score": 2.4,
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1
    assert "3" in result[0]["message"]
    assert "today" in result[0]["message"].lower()


def test_generate_preserves_priority_order():
    service = RecommendationService()

    signals = [
        {
            "type": "due_today",
            "severity": "high",
            "message": "Tasks are due today.",
            "evidence": {"tasks_due_today": 3},
            "priority_score": 3.6,
        },
        {
            "type": "task_pressure",
            "severity": "medium",
            "message": "High task pressure.",
            "evidence": {"pending_tasks": 6},
            "priority_score": 2.0,
        },
        {
            "type": "low_goal_progress",
            "severity": "low",
            "message": "Low goal progress.",
            "evidence": {
                "active_goals": 2,
                "average_progress": 20,
            },
            "priority_score": 1.0,
        },
    ]

    result = service.generate(signals)

    assert len(result) == 3

    assert [
        item["source_signal"] for item in result
    ] == [
        "due_today",
        "task_pressure",
        "low_goal_progress",
    ]

    assert [
        item["priority"] for item in result
    ] == [3.6, 2.0, 1.0]


def test_generate_preserves_priority_score_for_each_signal():
    service = RecommendationService()

    signals = [
        {
            "type": "habit_consistency",
            "severity": "medium",
            "message": "Low habit consistency.",
            "evidence": {
                "active_habits": 3,
                "consistency_rate": 40,
            },
            "priority_score": 1.8,
        },
        {
            "type": "task_completion",
            "severity": "high",
            "message": "Low task completion.",
            "evidence": {
                "created_tasks": 10,
                "completion_rate": 40,
            },
            "priority_score": 2.7,
        },
    ]

    result = service.generate(signals)

    assert result[0]["priority"] == 1.8
    assert result[1]["priority"] == 2.7

    assert result[0]["source_signal"] == "habit_consistency"
    assert result[1]["source_signal"] == "task_completion"


def test_generate_recommendation_without_priority_uses_zero():
    service = RecommendationService()

    signals = [
        {
            "type": "task_pressure",
            "severity": "high",
            "message": "High task pressure.",
            "evidence": {"pending_tasks": 10},
        }
    ]

    result = service.generate(signals)

    assert len(result) == 1
    assert result[0]["priority"] == 0