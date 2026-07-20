from django.contrib import admin
from .models import Project, ProjectMembership


class ProjectMembershipInline(admin.TabularInline):
    model = ProjectMembership
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'status', 'created_by', 'deadline', 'join_code', 'created_at')
    search_fields = ('title', 'description', 'join_code', 'supervisor_name')
    list_filter = ('category', 'status', 'created_at')
    inlines = [ProjectMembershipInline]


@admin.register(ProjectMembership)
class ProjectMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'project', 'role', 'is_active', 'joined_at')
    search_fields = ('user__username', 'project__title')
    list_filter = ('role', 'is_active', 'joined_at')