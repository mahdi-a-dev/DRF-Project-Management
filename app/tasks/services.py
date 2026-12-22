from tasks.models import Task

ALLOWED_STATUS_TRANSITIONS = {
    Task.Status.TODO: [
        Task.Status.IN_PROGRESS,
        Task.Status.CANCELED,
    ],
    Task.Status.IN_PROGRESS: [
        Task.Status.BLOCKED,
        Task.Status.DONE,
        Task.Status.CANCELED,
    ],
    Task.Status.BLOCKED: [
        Task.Status.IN_PROGRESS,
        Task.Status.CANCELED,
    ],
    Task.Status.DONE: [],
    Task.Status.CANCELED: [],
}


def can_transition(task, new_status):
    if task.status == new_status:
        return True

    return new_status in ALLOWED_STATUS_TRANSITIONS.get(task.status, [])
