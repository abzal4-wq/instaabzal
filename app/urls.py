from django.urls import path
from . import views

urlpatterns = [
    # auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # home
    path('', views.home_view, name='home'),
    path('search-users/', views.search_users_view, name='search_users'),

    # profile
    path('profile/', views.profile_view, name='profile'),
    path('edit_profile/', views.edit_profile_view, name='edit_profile'),
    path('user/<str:username>/', views.profile_user_view, name='user_profile'),
    path('follow/<str:username>/', views.follow_toggle, name='follow_toggle'),

    path('user/<str:username>/followers/', views.user_followers_list_view, name='user_followers_list'),
    path('user/<str:username>/following/', views.user_following_list_view, name='user_following_list'),

    # post
    path('add_post/', views.add_post_view, name='add_post'),
    path('post/<int:post_id>/', views.post_detail_view, name='post_detail'),
    path('post/<int:post_id>/like/', views.toggle_like_view, name='toggle_like'),
    path('send-users/', views.send_users_view, name='send_users'),
    path('send-post/', views.send_post_view, name='send_post'),
    path('reels/add/', views.add_reel_view, name='add_reel'),
    path('reels/', views.reel_list_view, name='reel_list'),
    path('reels/', views.reel_list, name='reel_list'),
    path('reels/<int:reel_id>/like/', views.like_reel, name='like_reel'),
    path('reels/<int:reel_id>/comment/', views.add_comment, name='add_comment'),

    # chat
    path('chat/<int:user_id>/', views.chat_view, name='chat'),
    path('chats/', views.chat_list_view, name='chat_list'),
]