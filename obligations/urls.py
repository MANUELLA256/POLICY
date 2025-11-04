from django.urls import path
from . import views

app_name = 'obligations'

urlpatterns = [
    path('', views.obligation_list, name='obligation_list'),
]
