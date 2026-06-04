from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Cleaned the collision: MainLandingView now correctly holds the primary index path
    path('', views.MainLandingView.as_view(), name='home'),
    path('submit-lead/', views.submit_lead, name='submit_lead'),
    path('api/map/markers/', views.map_markers_geojson_api, name='map_markers_api'),
]