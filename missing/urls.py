from django.urls import path
from . import views

app_name = 'missing'

urlpatterns = [
    path('', views.missing_list, name='missing_list'),
    path('<int:pk>/', views.missing_detail, name='missing_detail'),
    path('new/', views.create_missing, name='create_missing'),
    path('<int:pk>/edit/', views.edit_missing, name='edit_missing'),
    path('<int:pk>/resolve/', views.resolve_missing, name='resolve_missing'),
    path('<int:pk>/report-abuse/', views.abuse_missing, name='abuse_missing'),
    path('search/', views.AdvancedSearchPortal.as_view(), name='search_portal'),
]