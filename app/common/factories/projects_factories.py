from projects.models import Project, ProjectMember


def create_test_project(workspace, owner, **kwargs):
    defaults = {
        "workspace": workspace,
        "owner": owner,
        "title": "test project",
        "description": "",
    }
    defaults.update(kwargs)

    return Project.objects.create(**defaults)


def create_test_project_member(project, user, **kwargs):
    defaults = {
        "project": project,
        "user": user,
    }
    defaults.update(kwargs)

    return ProjectMember.objects.create(**defaults)
