from django.contrib import admin
from .models import Milestone


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'project',
        'due_date',
        'is_submitted',
        'submitted_at',
        'created_by',
        'created_at'
    )
    list_filter = ('is_submitted', 'due_date', 'created_at')
    search_fields = ('title', 'description', 'project__title', 'created_by__username')