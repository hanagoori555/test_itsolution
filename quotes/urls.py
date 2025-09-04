from django.urls import path
from . import views

app_name = 'quotes'

urlpatterns = [
    path('', views.index, name='index'),
    path('top/', views.top_quotes, name='top'),
    path('add/', views.add_quote, name='add'),
    path('vote/<int:pk>/', views.vote, name='vote'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
