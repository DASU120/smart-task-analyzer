# Smart Task Analyzer

A Django + Vanilla JS app that intelligently prioritizes your tasks using a custom scoring algorithm.

## How the Algorithm Works

The priority score is calculated as:

- **Overdue tasks**: +100 points  
- **Due in ≤3 days**: +50 points  
- **Due today**: +75 points  
- **Importance (1–10)**: multiplied by 6 → max +60  
- **Quick tasks (<2h)**: +15 points  

Total score = Urgency + (Importance × 6) + Effort Bonus

Higher score = higher priority.

> Why urgency > effort? Because deadlines drive real-world consequences. But quick wins are promoted to reduce task backlog.

## How to Run

1. Clone this repo.
2. Navigate to the project folder.
3. Set up virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows

4. Install dependencies:
   pip install -r requirements.txt

5. Start the server:
   python manage.py runserver

6. Open http://127.0.0.1:8000 in your browser.

7. Input Format (Example):

[
  {
    "title": "Finish project",
    "due_date": "2025-12-01",
    "importance": 9,
    "estimated_hours": 4
  },
  {
    "title": "Reply to email",
    "due_date": "2025-11-30",
    "importance": 4,
    "estimated_hours": 0.5
  }
]

8. Press Analyze or Suggest Top 3 for Today.

