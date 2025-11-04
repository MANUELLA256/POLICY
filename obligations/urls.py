from django.urls import path
from . import views

app_name = 'obligations'

urlpatterns = [
    path('', views.obligation_list, name='obligation_list'),
    path('create/', views.obligation_create, name='obligation_create'),
    path('edit/<int:obligation_id>/', views.obligation_edit, name='obligation_edit'),
    path('delete/<int:obligation_id>/', views.obligation_delete, name='obligation_delete'),
    path('detail/<int:obligation_id>/', views.obligation_detail, name='obligation_detail'),
    path('complete/<int:obligation_id>/', views.obligation_complete, name='obligation_complete'),
]
