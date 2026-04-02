from django.urls import path
from . import views

urlpatterns = [
    path('', views.story_list, name='story_list'),
    path('<int:id>/', views.story_view, name='story_view'),
    path('add/', views.add_story, name='add_story'),
    path('<int:story_id>/', views.story_view, name='story_view'),
]