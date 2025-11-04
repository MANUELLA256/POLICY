from django.urls import path
from . import views

app_name = 'policies'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('list/', views.policy_list, name='policy_list'),
    path('create/', views.policy_create, name='policy_create'),
    path('edit/<int:policy_id>/', views.policy_edit, name='policy_edit'),
    path('delete/<int:policy_id>/', views.policy_delete, name='policy_delete'),
    path('settings/', views.settings_view, name='settings'),
]
