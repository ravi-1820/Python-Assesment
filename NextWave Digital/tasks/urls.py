from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('task/new/', views.task_create, name='task_create'),
    path('task/<int:pk>/edit/', views.task_edit, name='task_edit'),
    path('task/<int:pk>/delete/', views.task_delete, name='task_delete'),
    path('team/new/', views.team_create, name='team_create'),
    path('team/<int:pk>/', views.team_board, name='team_board'),
    path('admin_panel/', views.admin_dashboard, name='admin_dashboard'),
]
