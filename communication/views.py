from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from projects.models import Project, ProjectMembership
from .forms import ProjectCommentForm, ProjectFileForm
from .models import ProjectComment, ProjectFile


def user_has_project_access(user, project):
    return ProjectMembership.objects.filter(
        project=project,
        user=user,
        is_active=True
    ).exists()


@login_required
def project_discussion(request, project_id):
    project = get_object_or_404(
        Project.objects.prefetch_related('memberships__user'),
        id=project_id
    )

    if not user_has_project_access(request.user, project):
        messages.error(request, 'You do not have access to this project.')
        return redirect('core:dashboard')

    comment_form = ProjectCommentForm()
    file_form = ProjectFileForm()

    if request.method == 'POST':
        if 'post_comment' in request.POST:
            comment_form = ProjectCommentForm(request.POST)
            file_form = ProjectFileForm()

            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.project = project
                comment.user = request.user
                comment.save()
                messages.success(request, 'Comment posted successfully.')
                return redirect('communication:project_discussion', project_id=project.id)

        elif 'upload_file' in request.POST:
            file_form = ProjectFileForm(request.POST, request.FILES)
            comment_form = ProjectCommentForm()

            if file_form.is_valid():
                project_file = file_form.save(commit=False)
                project_file.project = project
                project_file.uploaded_by = request.user
                project_file.save()
                messages.success(request, 'File uploaded successfully.')
                return redirect('communication:project_discussion', project_id=project.id)

    comments = ProjectComment.objects.filter(
        project=project
    ).select_related('user')

    files = ProjectFile.objects.filter(
        project=project
    ).select_related('uploaded_by')

    context = {
        'project': project,
        'comments': comments,
        'files': files,
        'comment_form': comment_form,
        'file_form': file_form,
    }
    return render(request, 'communication/project_discussion.html', context)
