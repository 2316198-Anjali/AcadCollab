from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.project_list, name='project_list'),
    path('create/', views.create_project, name='create_project'),
    path('join/', views.join_project, name='join_project'),
    path('<int:project_id>/', views.project_detail, name='project_detail'),
    path('<int:project_id>/status/<str:new_status>/', views.update_project_status, name='update_project_status'),
    path('<int:project_id>/contributions/', views.contribution_summary, name='contribution_summary'),
]