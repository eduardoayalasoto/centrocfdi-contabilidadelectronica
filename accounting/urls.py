from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('companies/', views.company_list, name='company_list'),
    path('companies/create/', views.company_create, name='company_create'),
    path('files/', views.file_list, name='file_list'),
    path('files/upload/', views.file_upload, name='file_upload'),
    path('files/<uuid:file_id>/', views.file_detail, name='file_detail'),
    path('files/<uuid:file_id>/download/<str:file_type>/', views.download_file, name='download_file'),
    path('api/files/<uuid:file_id>/status/', views.api_file_status, name='api_file_status'),
    path('layouts/catalogo/', views.catalogo_layout, name='catalogo_layout'),
    path('layouts/balanza/', views.balanza_layout, name='balanza_layout'),
    path('layouts/polizas/', views.polizas_layout, name='polizas_layout'),
]