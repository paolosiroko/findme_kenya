from django.urls import path
from . import views

app_name = 'found'

urlpatterns = [
    path('', views.found_list, name='found_list'),
    path('<int:pk>/', views.found_detail, name='found_detail'),
    path('new/', views.create_found, name='create_found'),
    path('<int:pk>/edit/', views.edit_found, name='edit_found'),
    path('<int:pk>/resolve/', views.resolve_found, name='resolve_found'),
    path('<int:pk>/report-abuse/', views.abuse_found, name='abuse_found'),
]