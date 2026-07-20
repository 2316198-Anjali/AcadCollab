from django.urls import path
from . import views

app_name = 'milestones'

urlpatterns = [
    path('project/<int:project_id>/', views.project_milestones, name='project_milestones'),
    path('submit/<int:milestone_id>/', views.submit_milestone, name='submit_milestone'),
    path('reopen/<int:milestone_id>/', views.reopen_milestone, name='reopen_milestone'),
    path('feedback/<int:milestone_id>/', views.update_milestone_feedback, name='update_milestone_feedback'),
]