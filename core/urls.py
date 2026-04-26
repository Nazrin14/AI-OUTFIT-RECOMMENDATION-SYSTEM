from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('similar/', views.similar_view, name='similar'),
    path('edit-dress/<int:id>/', views.edit_dress, name='edit_dress'),
    path('delete-dress/<int:id>/', views.delete_dress, name='delete_dress'),
    # 🔐 ADMIN
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # 👨‍💼 USERS
    path('users/', views.manage_users, name='manage_users'),
    path('delete-user/<int:id>/', views.delete_user, name='delete_user'),
    path('block-user/<int:id>/', views.block_user, name='block_user'),

    # 👗 DRESSES
    path('dresses/', views.manage_dresses, name='manage_dresses'),
    path('add-dress/', views.add_dress, name='add_dress'),
    path('delete-dress/<int:id>/', views.delete_dress, name='delete_dress'),

    # 📊 ANALYTICS
    path('analytics/', views.admin_analytics, name='analytics'),

    # 👗 STYLIST
    path('make-stylist/<int:id>/', views.make_stylist, name='make_stylist'),
    path('remove-stylist/<int:id>/', views.remove_stylist, name='remove_stylist'),
]