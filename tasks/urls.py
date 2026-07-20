from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('project/<int:project_id>/kanban/', views.project_kanban, name='project_kanban'),
    path('task/<int:task_id>/status/<str:new_status>/', views.update_task_status, name='update_task_status'),
    path('task/<int:task_id>/reassign/', views.reassign_task, name='reassign_task'),
]