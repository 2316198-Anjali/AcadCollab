from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from projects.models import Project, ProjectMembership
from .forms import MilestoneCreateForm, MilestoneFeedbackForm
from .models import Milestone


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
def project_milestones(request, project_id,):
    project = get_object_or_404(Project, id=project_id)

    if not user_has_project_access(request.user, project):
        messages.error(request, 'You do not have access to this project.')
        return redirect('core:dashboard')
    
    is_owner = user_is_project_owner(request.user, project)

    if request.method == 'POST':
        if not is_owner:
            messages.error(request, 'Only the project owner can create milestones.')
            return redirect('milestones:project_milestones', project_id=project.id)

        form = MilestoneCreateForm(request.POST)
        if form.is_valid():
            milestone = form.save(commit=False)
            milestone.project = project
            milestone.created_by = request.user
            milestone.save()
            messages.success(request, 'Milestone created successfully.')
            return redirect('milestones:project_milestones', project_id=project.id)
    else:
        form = MilestoneCreateForm()

    pending_milestones = Milestone.objects.filter(
        project=project,
        is_submitted=False
    ).order_by('due_date', '-created_at')

    submitted_milestones = Milestone.objects.filter(
        project=project,
        is_submitted=True
    ).order_by('-submitted_at', '-created_at')

    context = {
        'project': project,
        'form': form,
        'pending_milestones': pending_milestones,
        'submitted_milestones': submitted_milestones,
    }
    return render(request, 'milestones/project_milestones.html', context)


@login_required
def submit_milestone(request, milestone_id):
    milestone = get_object_or_404(Milestone, id=milestone_id)

    if not user_has_project_access(request.user, milestone.project):
        messages.error(request, 'You do not have access to this milestone.')
        return redirect('core:dashboard')

    milestone.is_submitted = True
    milestone.submitted_at = timezone.now()
    milestone.save()

    messages.success(request, 'Milestone submitted successfully.')
    return redirect('milestones:project_milestones', project_id=milestone.project.id)


@login_required
def reopen_milestone(request, milestone_id):
    milestone = get_object_or_404(Milestone, id=milestone_id)

    if not user_has_project_access(request.user, milestone.project):
        messages.error(request, 'You do not have access to this milestone.')
        return redirect('core:dashboard')

    milestone.is_submitted = False
    milestone.submitted_at = None
    milestone.save()

    messages.success(request, 'Milestone reopened successfully.')
    return redirect('milestones:project_milestones', project_id=milestone.project.id)


@login_required
def update_milestone_feedback(request, milestone_id):
    milestone = get_object_or_404(Milestone, id=milestone_id)

    if not user_has_project_access(request.user, milestone.project):
        messages.error(request, 'You do not have access to this milestone.')
        return redirect('core:dashboard')

    if request.method == 'POST':
        form = MilestoneFeedbackForm(request.POST, instance=milestone)
        if form.is_valid():
            feedback_obj = form.save(commit=False)
            feedback_obj.feedback_updated_at = timezone.now()
            feedback_obj.save()
            messages.success(request, 'Feedback updated successfully.')
        else:
            messages.error(request, 'Could not update feedback.')

    return redirect('milestones:project_milestones', project_id=milestone.project.id)