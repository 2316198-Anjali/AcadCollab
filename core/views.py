from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from projects.models import Project
from tasks.models import Task


def home(request):
    return render(request, 'core/home.html')


@login_required
def dashboard(request):
    accessible_projects = Project.objects.filter(
        memberships__user=request.user,
        memberships__is_active=True
    ).distinct()

    recent_projects = accessible_projects.filter(status='active')[:6]

    owned_projects = accessible_projects.filter(created_by=request.user).count()
    active_projects = accessible_projects.filter(status='active').count()
    completed_projects = accessible_projects.filter(status='completed').count()
    archived_projects = accessible_projects.filter(status='archived').count()
    suspended_projects = accessible_projects.filter(status='suspended').count()

    total_tasks = Task.objects.filter(
        project__memberships__user=request.user,
        project__memberships__is_active=True
    ).distinct().count()

    context = {
        'projects': recent_projects,
        'total_projects': accessible_projects.count(),
        'owned_projects': owned_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'archived_projects': archived_projects,
        'suspended_projects': suspended_projects,
        'total_tasks': total_tasks,
    }
    return render(request, 'core/dashboard.html', context)