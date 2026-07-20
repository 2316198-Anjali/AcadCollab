from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from projects.models import Project, ProjectMembership
from .forms import TaskCreateForm, TaskReassignForm
from .models import Task


def user_has_project_access(user, project):
    return ProjectMembership.objects.filter(
        project=project,
        user=user,
        is_active=True
    ).exists()


def user_is_project_owner(user, project):
    return ProjectMembership.objects.filter(
        project=project,
        user=user,
        role='owner',
        is_active=True
    ).exists()


@login_required
def project_kanban(request, project_id):
    project = get_object_or_404(
        Project.objects.prefetch_related('memberships__user'),
        id=project_id
    )

    if not user_has_project_access(request.user, project):
        messages.error(request, 'You do not have access to this project.')
        return redirect('core:dashboard')

    is_owner = user_is_project_owner(request.user, project)

    if request.method == 'POST':
        if not is_owner:
            messages.error(request, 'Only the project owner can create tasks.')
            return redirect('tasks:project_kanban', project_id=project.id)

        form = TaskCreateForm(request.POST, project=project)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, 'Task created successfully.')
            return redirect('tasks:project_kanban', project_id=project.id)
    else:
        form = TaskCreateForm(project=project)

    todo_tasks = Task.objects.filter(
        project=project,
        status='todo'
    ).select_related('assigned_to', 'created_by').order_by('-created_at')

    in_progress_tasks = Task.objects.filter(
        project=project,
        status='in_progress'
    ).select_related('assigned_to', 'created_by').order_by('-created_at')

    done_tasks = Task.objects.filter(
        project=project,
        status='done'
    ).select_related('assigned_to', 'created_by').order_by('-created_at')

    context = {
        'project': project,
        'form': form,
        'todo_tasks': todo_tasks,
        'in_progress_tasks': in_progress_tasks,
        'done_tasks': done_tasks,
        'is_owner': is_owner,
    }
    return render(request, 'tasks/project_kanban.html', context)


@login_required
def update_task_status(request, task_id, new_status):
    task = get_object_or_404(Task, id=task_id)

    if not user_has_project_access(request.user, task.project):
        messages.error(request, 'You do not have access to this task.')
        return redirect('core:dashboard')

    allowed_statuses = ['todo', 'in_progress', 'done']
    if new_status not in allowed_statuses:
        messages.error(request, 'Invalid task status.')
        return redirect('tasks:project_kanban', project_id=task.project.id)

    if task.assigned_to is None:
        messages.error(request, 'This task is not assigned to anyone yet.')
        return redirect('tasks:project_kanban', project_id=task.project.id)

    if task.assigned_to != request.user:
        messages.error(request, 'Only the assigned user can move this task.')
        return redirect('tasks:project_kanban', project_id=task.project.id)

    task.status = new_status
    task.save()

    messages.success(request, 'Task status updated successfully.')
    return redirect('tasks:project_kanban', project_id=task.project.id)


@login_required
def reassign_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if not user_has_project_access(request.user, task.project):
        messages.error(request, 'You do not have access to this task.')
        return redirect('core:dashboard')

    if not user_is_project_owner(request.user, task.project):
        messages.error(request, 'Only the project owner can reassign tasks.')
        return redirect('tasks:project_kanban', project_id=task.project.id)

    if request.method == 'POST':
        form = TaskReassignForm(request.POST, project=task.project, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task reassigned successfully.')
        else:
            messages.error(request, 'Could not reassign task.')

    return redirect('tasks:project_kanban', project_id=task.project.id)