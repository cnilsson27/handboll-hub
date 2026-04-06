from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    # Denna rad ger oss färdiga länkar som /accounts/login/ och /accounts/logout/
    path('accounts/', include('django.contrib.auth.urls')), 
    path('', include('team_hub.urls')),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='team_hub/login.html'), name='login'),
]