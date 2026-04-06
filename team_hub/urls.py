from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('log/add/', views.add_daily_log, name='add_daily_log'),
    path('player/<int:pk>/', views.player_detail, name='player_detail'),
    path('player/<int:pk>/add_shot/', views.add_shot, name='add_shot'), # <-- NY RAD
    path('my-log/add/', views.player_add_log, name='player_add_log'),
    path('my-wellness/add/', views.player_add_wellness, name='player_add_wellness'),
    path('player/<int:pk>/add-test/', views.add_physical_test, name='add_physical_test'),
    path('player/<int:pk>/add-injury/', views.add_injury, name='add_injury'),
    path('scouting/', views.scouting_dashboard, name='scouting_dashboard'),
]