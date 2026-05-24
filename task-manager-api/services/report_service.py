from datetime import timedelta
from werkzeug.exceptions import NotFound
from utils.constants import VALID_TASK_STATUSES, CLOSED_TASK_STATUSES
from repositories import task_repository, user_repository, category_repository
from utils.time import utcnow


def _is_overdue(task):
    return (
        task.due_date
        and task.due_date < utcnow()
        and task.status not in CLOSED_TASK_STATUSES
    )


def summary_report():
    all_tasks = task_repository.list_all(eager=True)
    total_tasks = len(all_tasks)

    status_counts = {s: 0 for s in VALID_TASK_STATUSES}
    priority_counts = {p: 0 for p in range(1, 6)}
    overdue_list = []
    for t in all_tasks:
        status_counts[t.status] = status_counts.get(t.status, 0) + 1
        priority_counts[t.priority] = priority_counts.get(t.priority, 0) + 1
        if _is_overdue(t):
            overdue_list.append({
                'id': t.id,
                'title': t.title,
                'due_date': str(t.due_date),
                'days_overdue': (utcnow() - t.due_date).days,
            })

    seven_days_ago = utcnow() - timedelta(days=7)
    recent_tasks = task_repository.created_since(seven_days_ago)
    recent_done = task_repository.completed_since(seven_days_ago)

    users = user_repository.list_all()
    user_stats = []
    for u in users:
        user_tasks = [t for t in all_tasks if t.user_id == u.id]
        total = len(user_tasks)
        completed = sum(1 for t in user_tasks if t.status == 'done')
        user_stats.append({
            'user_id': u.id,
            'user_name': u.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': round((completed / total) * 100, 2) if total > 0 else 0,
        })

    return {
        'generated_at': str(utcnow()),
        'overview': {
            'total_tasks': total_tasks,
            'total_users': user_repository.count_total(),
            'total_categories': category_repository.count_total(),
        },
        'tasks_by_status': {
            'pending': status_counts.get('pending', 0),
            'in_progress': status_counts.get('in_progress', 0),
            'done': status_counts.get('done', 0),
            'cancelled': status_counts.get('cancelled', 0),
        },
        'tasks_by_priority': {
            'critical': priority_counts.get(1, 0),
            'high': priority_counts.get(2, 0),
            'medium': priority_counts.get(3, 0),
            'low': priority_counts.get(4, 0),
            'minimal': priority_counts.get(5, 0),
        },
        'overdue': {'count': len(overdue_list), 'tasks': overdue_list},
        'recent_activity': {
            'tasks_created_last_7_days': recent_tasks,
            'tasks_completed_last_7_days': recent_done,
        },
        'user_productivity': user_stats,
    }


def user_report(user_id):
    user = user_repository.get(user_id)
    if not user:
        raise NotFound('Usuário não encontrado')

    tasks = task_repository.list_by_user(user_id)
    counts = {'done': 0, 'pending': 0, 'in_progress': 0, 'cancelled': 0}
    overdue = 0
    high_priority = 0
    for t in tasks:
        counts[t.status] = counts.get(t.status, 0) + 1
        if t.priority <= 2:
            high_priority += 1
        if _is_overdue(t):
            overdue += 1

    total = len(tasks)
    done = counts['done']
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': total,
            'done': done,
            'pending': counts['pending'],
            'in_progress': counts['in_progress'],
            'cancelled': counts['cancelled'],
            'overdue': overdue,
            'high_priority': high_priority,
            'completion_rate': round((done / total) * 100, 2) if total > 0 else 0,
        },
    }
