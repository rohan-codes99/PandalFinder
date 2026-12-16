from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('pandals/', views.pandal_list, name='pandal_list'),
    path('pandals/<int:pk>/', views.pandal_detail, name='pandal_detail'),
    path('pandals/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.sign_in, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.sign_out, name='logout'),
]
