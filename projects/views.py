from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JoinProjectForm, ProjectCreateForm
from .models import Project, ProjectMembership

from django.db.models import Count, Q
from tasks.models import Task
from milestones.models import Milestone
from communication.models import ProjectComment, ProjectFile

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
def project_list(request):
    projects = Project.objects.filter(
        memberships__user=request.user,
        memberships__is_active=True
    ).distinct()

    return render(request, 'projects/project_list.html', {
        'projects': projects
    })


@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectCreateForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()

            ProjectMembership.objects.create(
                user=request.user,
                project=project,
                role='owner'
            )

            messages.success(request, 'Project workspace created successfully.')
            return redirect('projects:project_detail', project_id=project.id)
    else:
        form = ProjectCreateForm()

    return render(request, 'projects/create_project.html', {
        'form': form
    })


@login_required
def join_project(request):
    if request.method == 'POST':
        form = JoinProjectForm(request.POST)
        if form.is_valid():
            join_code = form.cleaned_data['join_code'].strip().upper()

            try:
                project = Project.objects.get(join_code=join_code)
            except Project.DoesNotExist:
                messages.error(request, 'Invalid join code.')
                return redirect('projects:join_project')

            existing_membership = ProjectMembership.objects.filter(
                user=request.user,
                project=project
            ).first()

            if existing_membership and existing_membership.is_active:
                messages.info(request, 'You already have access to this project.')
                return redirect('projects:project_detail', project_id=project.id)

            if existing_membership and not existing_membership.is_active:
                existing_membership.is_active = True
                existing_membership.save()
                messages.success(request, 'You have rejoined the project.')
                return redirect('projects:project_detail', project_id=project.id)

            ProjectMembership.objects.create(
                user=request.user,
                project=project,
                role='member',
                is_active=True
            )
            messages.success(request, 'You joined the project successfully.')
            return redirect('projects:project_detail', project_id=project.id)
    else:
        form = JoinProjectForm()

    return render(request, 'projects/join_project.html', {
        'form': form
    })


@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if not user_has_project_access(request.user, project):
        messages.error(request, 'You do not have access to this project.')
        return redirect('core:dashboard')

    members = ProjectMembership.objects.filter(
        project=project,
        is_active=True
    ).select_related('user')

    context = {
        'project': project,
        'members': members,
        'is_owner': user_is_project_owner(request.user, project),
    }
    return render(request, 'projects/project_detail.html', context)


@login_required
def update_project_status(request, project_id, new_status):
    project = get_object_or_404(Project, id=project_id)

    if not user_is_project_owner(request.user, project):
        messages.error(request, 'Only the project owner can change project status.')
        return redirect('projects:project_detail', project_id=project.id)

    allowed_statuses = ['active', 'completed', 'archived', 'suspended']
    if new_status not in allowed_statuses:
        messages.error(request, 'Invalid project status.')
        return redirect('projects:project_detail', project_id=project.id)

    project.status = new_status
    project.save()

    messages.success(request, f'Project status updated to {project.get_status_display()}.')
    return redirect('projects:project_detail', project_id=project.id)

@login_required
def contribution_summary(request, project_id):
    project = get_object_or_404(
        Project.objects.prefetch_related('memberships__user'),
        id=project_id
    )

    if not user_has_project_access(request.user, project):
        messages.error(request, 'You do not have access to this project.')
        return redirect('core:dashboard')

    memberships = ProjectMembership.objects.filter(
        project=project,
        is_active=True
    ).select_related('user')

    summary_rows = []

    for membership in memberships:
        member = membership.user

        assigned_tasks_count = Task.objects.filter(
            project=project,
            assigned_to=member
        ).count()

        completed_tasks_count = Task.objects.filter(
            project=project,
            assigned_to=member,
            status='done'
        ).count()

        created_tasks_count = Task.objects.filter(
            project=project,
            created_by=member
        ).count()

        milestones_created_count = Milestone.objects.filter(
            project=project,
            created_by=member
        ).count()

        comments_posted_count = ProjectComment.objects.filter(
            project=project,
            user=member
        ).count()

        files_uploaded_count = ProjectFile.objects.filter(
            project=project,
            uploaded_by=member
        ).count()

        summary_rows.append({
            'member': member,
            'role': membership.get_role_display(),
            'assigned_tasks_count': assigned_tasks_count,
            'completed_tasks_count': completed_tasks_count,
            'created_tasks_count': created_tasks_count,
            'milestones_created_count': milestones_created_count,
            'comments_posted_count': comments_posted_count,
            'files_uploaded_count': files_uploaded_count,
        })

    context = {
        'project': project,
        'summary_rows': summary_rows,
    }
    return render(request, 'projects/contribution_summary.html', context)