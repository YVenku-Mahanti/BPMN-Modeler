from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('users/invite/', views.invite_user, name='invite_user'),
    path('users/', views.list_users, name='list_users'),
    path('users/<uuid:user_id>/', views.manage_user, name='manage_user'),
    path('accept-invitation/<str:token>/', views.accept_invitation, name='accept_invitation'),
]