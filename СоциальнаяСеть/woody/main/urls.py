from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Аутентификация
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    # Главная и лента
    path('', views.feed, name='feed'),
    path('feed/', views.feed, name='feed'),

    # Посты
    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:post_id>/like/', views.like_post, name='like_post'),
    path('post/<int:post_id>/comment/', views.add_comment, name='add_comment'),

    # Профиль
    path('profile/<str:username>/', views.profile, name='profile'),
    path('settings/', views.settings, name='settings'),

    # Друзья
    path('friends/', views.friends, name='friends'),
    path('friends/search/', views.search_friends, name='search_friends'),
    path('friends/send/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('friends/accept/<int:request_id>/', views.accept_friend_request, name='accept_friend_request'),
    path('friends/reject/<int:request_id>/', views.reject_friend_request, name='reject_friend_request'),
    path('friends/remove/<int:user_id>/', views.remove_friend, name='remove_friend'),

    # Сообщения
    path('messages/', views.messages_page, name='messages'),
    path('messages/<int:user_id>/', views.conversation, name='conversation'),
    path('messages/send/<int:user_id>/', views.send_message, name='send_message'),
    path('messages/new/<int:conversation_id>/<int:last_message_id>/', views.get_new_messages, name='get_new_messages'),
    path('messages/start/<int:user_id>/', views.start_conversation, name='start_conversation'),

    # Другие
    path('notifications/', views.notifications, name='notifications'),
    path('search/', views.search_page, name='search'),
]

handler404 = 'main.views.custom_404_view'