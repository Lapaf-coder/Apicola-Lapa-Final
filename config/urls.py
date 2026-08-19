from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    path('admin/', admin.site.urls),

    path('', include('accounts.urls')),

    path('colmenas/', include('colmenas.urls')),

    path('produccion/', include('produccion.urls')),

    path('inventario/', include('inventario.urls')),

    path('ventas/', include('ventas.urls')),

    path('reportes/', include('reportes.urls')),

]
