from django.urls import path
from . import views

app_name = 'communication'

urlpatterns = [
    path('project/<int:project_id>/', views.project_discussion, name='project_discussion'),
]