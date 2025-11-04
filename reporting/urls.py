from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    path('', views.reports_dashboard, name='dashboard'),
    path('generate/', views.generate_report, name='generate'),
    path('download/<int:report_id>/', views.download_report, name='download_report'),
    path('analytics/', views.report_analytics, name='analytics'),
    path('api/data/', views.api_report_data, name='api_data'),
]
