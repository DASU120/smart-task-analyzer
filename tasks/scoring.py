from datetime import date

def calculate_task_score(task_data):
    """
    Calculates a priority score.
    Higher score = Higher priority.
    Input: dict with keys: 'due_date' (date obj), 'importance' (int), 'estimated_hours' (int)
    """
    score = 0
    today = date.today()

    # Handle missing fields gracefully
    due_date = task_data.get('due_date')
    importance = task_data.get('importance', 5)
    estimated_hours = task_data.get('estimated_hours', 1)

    # Clamp importance to 1–10
    importance = max(1, min(10, importance))
    estimated_hours = max(0, estimated_hours)

    # --- Urgency ---
    if due_date:
        try:
            days_until_due = (due_date - today).days
            if days_until_due < 0:
                score += 100  # Overdue
            elif days_until_due == 0:
                score += 75   # Due today
            elif days_until_due <= 3:
                score += 50   # Due soon
            elif days_until_due <= 7:
                score += 20
        except Exception:
            score += 0  # Invalid date → ignore urgency
    else:
        # No due date → less urgent
        score += 0

    # --- Importance (weighted heavily) ---
    score += importance * 6

    # --- Effort: reward quick wins ---
    if estimated_hours <= 2:
        score += 15
    elif estimated_hours <= 5:
        score += 5
    # Long tasks get no bonus (or penalty if needed, but not here)

    # --- Dependencies: not blocking, just info (we won't penalize for now) ---
    # Future: could deprioritize if dependencies unmet, but skipping for MVP

    return round(score, 2)