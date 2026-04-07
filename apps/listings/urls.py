from django.urls import path
from . import views

app_name = 'listings'

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.listing_list, name='list'),
    path('listing/<int:pk>/', views.listing_detail, name='detail'),
    path('listing/new/', views.listing_create, name='create'),
    path('listing/<int:pk>/edit/', views.listing_edit, name='edit'),
    path('listing/<int:pk>/delete/', views.listing_delete, name='delete'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
