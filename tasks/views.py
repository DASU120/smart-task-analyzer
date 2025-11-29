import json
from datetime import datetime, date
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .scoring import calculate_task_score

def parse_date(date_str):
    """Try to parse common date formats."""
    if isinstance(date_str, str):
        for fmt in ('%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%Y/%m/%d'):
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        return None  # Unparseable
    elif isinstance(date_str, date):
        return date_str
    return None

@csrf_exempt
@require_http_methods(["POST"])
def analyze_tasks(request):
    try:
        data = json.loads(request.body)
        if not isinstance(data, list):
            return JsonResponse({'error': 'Input must be a list of tasks.'}, status=400)
        
        processed_tasks = []
        for task in data:
            # Convert date string to date object
            due_date = parse_date(task.get('due_date'))
            task_copy = {
                'title': task.get('title', 'Untitled'),
                'due_date': due_date,
                'importance': task.get('importance', 5),
                'estimated_hours': task.get('estimated_hours', 1),
                'dependencies': task.get('dependencies', []),
                'original': task  # keep original for response
            }
            score = calculate_task_score(task_copy)
            task_copy['priority_score'] = score
            processed_tasks.append(task_copy)
        
        # Sort by score descending
        processed_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        
        # Return simplified JSON-friendly version
        result = [
            {
                'title': t['title'],
                'due_date': t['due_date'].isoformat() if t['due_date'] else None,
                'importance': t['importance'],
                'estimated_hours': t['estimated_hours'],
                'dependencies': t['dependencies'],
                'priority_score': t['priority_score']
            }
            for t in processed_tasks
        ]
        return JsonResponse(result, safe=False)
    
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Internal error: {str(e)}'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def suggest_today(request):
    try:
        data = json.loads(request.body)
        if not isinstance(data, list):
            return JsonResponse({'error': 'Input must be a list.'}, status=400)

        today = date.today()
        processed = []
        for task in data:
            due_date = parse_date(task.get('due_date'))
            task_item = {
                'title': task.get('title', 'Untitled'),
                'due_date': due_date,
                'importance': task.get('importance', 5),
                'estimated_hours': task.get('estimated_hours', 1),
            }
            score = calculate_task_score(task_item)
            task_item['score'] = score
            processed.append(task_item)

        # Filter: due today or overdue
        urgent_tasks = [
            t for t in processed
            if t['due_date'] is None or t['due_date'] <= today
        ]

        # If none urgent, take top 3 overall
        if not urgent_tasks:
            urgent_tasks = sorted(processed, key=lambda x: x['score'], reverse=True)[:3]

        # Otherwise, sort urgent by score and take top 3
        top_3 = sorted(urgent_tasks, key=lambda x: x['score'], reverse=True)[:3]

        suggestions = []
        for t in top_3:
            due_info = "Overdue" if t['due_date'] and t['due_date'] < today else "Due today" if t['due_date'] == today else "No deadline"
            if t['due_date'] and t['due_date'] > today:
                due_info = f"Due {t['due_date']}"
            explanation = f"High priority due to {due_info} and importance level {t['importance']}."
            if t['estimated_hours'] <= 2:
                explanation += " It's a quick win!"
            suggestions.append({
                'title': t['title'],
                'explanation': explanation
            })

        return JsonResponse(suggestions, safe=False)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)