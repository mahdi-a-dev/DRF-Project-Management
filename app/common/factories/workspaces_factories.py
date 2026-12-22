from workspaces.models import Workspace, WorkspaceMember


def create_test_workspace(owner, **kwargs):
    defaults = {
        "owner": owner,
        "title": "Test Workspace",
        "description": "",
    }
    defaults.update(kwargs)

    return Workspace.objects.create(**defaults)


def create_test_workspace_member(workspace, user, **kwargs):
    defaults = {
        "workspace": workspace,
        "user": user,
        "role": "member",
    }
    defaults.update(kwargs)

    return WorkspaceMember.objects.create(**defaults)
