"""
URL configuration for ConfirmBank Policy Tracker project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('authentication.urls')),
    path('', RedirectView.as_view(url='/auth/login/', permanent=False)),
    path('dashboard/', include('policies.urls')),
    path('policies/', include('policies.urls')),
    path('attestations/', include('attestations.urls')),
    path('obligations/', include('obligations.urls')),
    path('reports/', include('reporting.urls')),
]
