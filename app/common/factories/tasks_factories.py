from tasks.models import Task


def create_test_task(project, created_by, assigned_to, **kwargs):
    defaults = {
        "project": project,
        "created_by": created_by,
        "assigned_to": assigned_to,
        "title": "Test Task",
        "description": "This is a test task",
    }
    defaults.update(kwargs)

    return Task.objects.create(**defaults)
