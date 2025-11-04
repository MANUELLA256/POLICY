from django.urls import path
from . import views

app_name = 'attestations'

urlpatterns = [
    path('', views.attestation_list, name='attestation_list'),
    
    # Attestation management
    path('create/', views.attestation_create, name='attestation_create'),
    path('edit/<int:attestation_id>/', views.attestation_edit, name='attestation_edit'),
    path('delete/<int:attestation_id>/', views.attestation_delete, name='attestation_delete'),
    path('bulk-assign/', views.attestation_bulk_assign, name='attestation_bulk_assign'),
    path('complete/<int:attestation_id>/', views.attestation_complete, name='attestation_complete'),
    
    # Staff management
    path('staff/', views.staff_member_list, name='staff_member_list'),
    path('staff/create/', views.staff_member_create, name='staff_member_create'),
    path('staff/edit/<int:staff_id>/', views.staff_member_edit, name='staff_member_edit'),
    path('staff/delete/<int:staff_id>/', views.staff_member_delete, name='staff_member_delete'),
    path('staff/detail/<int:staff_id>/', views.staff_member_detail, name='staff_member_detail'),
]
