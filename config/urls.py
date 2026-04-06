from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Denna rad ger oss färdiga länkar som /accounts/login/ och /accounts/logout/
    path('accounts/', include('django.contrib.auth.urls')), 
    path('', include('team_hub.urls')),
]