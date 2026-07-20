from django.contrib import admin
from .models import ProjectComment, ProjectFile


@admin.register(ProjectComment)
class ProjectCommentAdmin(admin.ModelAdmin):
    list_display = ('project', 'user', 'created_at')
    search_fields = ('project__title', 'user__username', 'message')
    list_filter = ('created_at',)


@admin.register(ProjectFile)
class ProjectFileAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'uploaded_by', 'uploaded_at')
    search_fields = ('title', 'project__title', 'uploaded_by__username')
    list_filter = ('uploaded_at',)