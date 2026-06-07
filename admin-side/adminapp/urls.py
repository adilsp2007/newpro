from django.urls import path
# pyrefly: ignore [missing-import]
from . import views

urlpatterns = [
    path('', views.admin_login, name='admin_login'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('create/', views.admin_create_user, name='admin_create'),
    path('update/<int:user_id>/', views.admin_update_user, name='admin_update'),
    path('delete/<int:user_id>/', views.admin_delete_user, name='admin_delete'),
]
