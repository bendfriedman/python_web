from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('app/', include('app_my_cool_website.urls')),
    path('user/', include('django.contrib.auth.urls')),
    path('UserAdmin/', include('UserAdmin.urls')),
    path('albums/', include('Albums.urls'))
]
