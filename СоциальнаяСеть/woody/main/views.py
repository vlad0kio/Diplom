from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login, logout as auth_logout, authenticate
from django.contrib import messages as django_messages  # Переименовываем чтобы избежать конфликтов
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Max, Count
from .models import Post, Like, Comment, Profile, FriendRequest, Friendship, Conversation, Message


# ========== АУТЕНТИФИКАЦИЯ ==========
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username or not email or not password1 or not password2:
            return render(request, 'main/register.html', {'error': 'Все поля обязательны'})

        if len(password1) < 8:
            return render(request, 'main/register.html', {'error': 'Пароль должен содержать минимум 8 символов'})

        if password1 != password2:
            return render(request, 'main/register.html', {'error': 'Пароли не совпадают'})

        if User.objects.filter(username=username).exists():
            return render(request, 'main/register.html', {'error': 'Пользователь с таким именем уже существует'})

        if User.objects.filter(email=email).exists():
            return render(request, 'main/register.html', {'error': 'Пользователь с таким email уже существует'})

        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1
            )

            login(request, user)
            django_messages.success(request, f'Аккаунт {username} создан!')
            return redirect('feed')

        except Exception as e:
            return render(request, 'main/register.html', {'error': f'Ошибка при создании пользователя: {str(e)}'})

    return render(request, 'main/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('feed')
        else:
            return render(request, 'main/login.html', {'error': 'Неверное имя пользователя или пароль'})

    return render(request, 'main/login.html')


def logout_view(request):
    """Выход из системы"""
    auth_logout(request)
    return redirect('login')


# ========== ЛЕНТА И ПОСТЫ ==========
@login_required
def feed(request):
    posts_list = Post.objects.all().order_by('-created_at')

    paginator = Paginator(posts_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    for post in page_obj:
        post.likes_count = Like.objects.filter(post=post).count()
        post.comments_count = Comment.objects.filter(post=post).count()
        post.recent_comments = Comment.objects.filter(post=post)[:2]
        post.is_liked = Like.objects.filter(post=post, user=request.user).exists()

    context = {
        'posts': page_obj,
        'page_obj': page_obj,
        'is_paginated': paginator.num_pages > 1,
    }

    return render(request, 'main/feed.html', context)


@login_required
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Post.objects.create(author=request.user, content=content)
    return redirect('feed')


@login_required
@require_POST
def like_post(request, post_id):
    """Лайк/дизлайк поста"""
    try:
        post = Post.objects.get(id=post_id)
        like, created = Like.objects.get_or_create(post=post, user=request.user)

        if not created:
            like.delete()

        likes_count = Like.objects.filter(post=post).count()

        return JsonResponse({
            'success': True,
            'likes_count': likes_count,
            'is_liked': created
        })

    except Post.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Пост не найден'
        }, status=404)


@login_required
@require_POST
def add_comment(request, post_id):
    """Добавление комментария к посту"""
    try:
        post = Post.objects.get(id=post_id)
        text = request.POST.get('text', '').strip()

        if not text:
            return JsonResponse({'success': False, 'error': 'Комментарий не может быть пустым'})

        comment = Comment.objects.create(post=post, author=request.user, text=text)

        # Получаем URL аватарки
        avatar_url = ''
        if hasattr(request.user, 'profile') and request.user.profile.avatar:
            avatar_url = request.user.profile.avatar.url

        return JsonResponse({
            'success': True,
            'username': request.user.username,
            'avatar_url': avatar_url,
            'text': text,
            'comment_id': comment.id
        })

    except Post.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Пост не найден'
        }, status=404)


# ========== ПРОФИЛЬ ==========
@login_required
def profile(request, username):
    """Страница профиля пользователя"""
    try:
        user = User.objects.get(username=username)
        is_own_profile = (user == request.user)

        # Получаем посты пользователя
        user_posts = Post.objects.filter(author=user).order_by('-created_at')

        # Пагинация
        paginator = Paginator(user_posts, 12)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        # Добавляем данные к постам
        for post in page_obj:
            post.likes_count = Like.objects.filter(post=post).count()
            post.comments_count = Comment.objects.filter(post=post).count()
            post.is_liked = Like.objects.filter(post=post, user=request.user).exists()

        context = {
            'profile_user': user,
            'is_own_profile': is_own_profile,
            'posts': page_obj,
            'page_obj': page_obj,
            'is_paginated': paginator.num_pages > 1,
        }

        return render(request, 'main/profile.html', context)

    except User.DoesNotExist:
        return render(request, 'main/user_not_found.html', {
            'username': username,
            'title': 'Пользователь не найден'
        })


@login_required
def settings(request):
    if request.method == 'POST':
        user = request.user
        user.email = request.POST.get('email', user.email)
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.save()

        if hasattr(user, 'profile'):
            user.profile.bio = request.POST.get('bio', user.profile.bio)
            user.profile.save()

        django_messages.success(request, 'Настройки сохранены!')
        return redirect('settings')

    return render(request, 'main/settings.html')


# ========== ДРУЗЬЯ ==========
@login_required
def friends(request):
    """Список друзей и заявок"""
    # Получаем друзей пользователя
    friendships = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    )

    friends_list = []
    for friendship in friendships:
        if friendship.user1 == request.user:
            friend = friendship.user2
        else:
            friend = friendship.user1

        # Получаем профиль друга
        try:
            friend.profile = Profile.objects.get(user=friend)
        except Profile.DoesNotExist:
            friend.profile = Profile.objects.create(user=friend)

        friends_list.append(friend)

    # Получаем входящие заявки
    incoming_requests = FriendRequest.objects.filter(
        to_user=request.user,
        status='pending'
    ).select_related('from_user')

    # Получаем исходящие заявки
    outgoing_requests = FriendRequest.objects.filter(
        from_user=request.user,
        status='pending'
    ).select_related('to_user')

    context = {
        'title': 'Друзья',
        'friends': friends_list,
        'incoming_requests': incoming_requests,
        'outgoing_requests': outgoing_requests,
    }
    return render(request, 'main/friends.html', context)


@login_required
def search_friends(request):
    """Поиск пользователей"""
    query = request.GET.get('q', '').strip()
    results = []

    if query:
        # Ищем пользователей
        results = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)

    # Добавляем информацию о статусе дружбы
    for user in results:
        user.is_friend = Friendship.objects.filter(
            (Q(user1=request.user) & Q(user2=user)) |
            (Q(user1=user) & Q(user2=request.user))
        ).exists()

        user.sent_request = FriendRequest.objects.filter(
            from_user=request.user,
            to_user=user,
            status='pending'
        ).exists()

        # Получаем первую входящую заявку (если есть)
        user.received_request = FriendRequest.objects.filter(
            from_user=user,
            to_user=request.user,
            status='pending'
        ).first()

        # Получаем профиль пользователя
        try:
            user.profile = Profile.objects.get(user=user)
        except Profile.DoesNotExist:
            user.profile = Profile.objects.create(user=user)

    context = {
        'title': 'Поиск друзей',
        'query': query,
        'results': results,
    }

    return render(request, 'main/search_friends.html', context)


@login_required
@require_POST
def send_friend_request(request, user_id):
    try:
        to_user = get_object_or_404(User, id=user_id)

        if request.user.id == user_id:
            return JsonResponse({
                'success': False,
                'message': 'Нельзя отправить запрос самому себе'
            })

        # Проверяем дружбу
        are_friends = Friendship.objects.filter(
            (Q(user1=request.user) & Q(user2=to_user)) |
            (Q(user1=to_user) & Q(user2=request.user))
        ).exists()

        if are_friends:
            return JsonResponse({
                'success': False,
                'message': 'Вы уже друзья с этим пользователем'
            })

        # Ищем существующий запрос
        existing_request = FriendRequest.objects.filter(
            from_user=request.user,
            to_user=to_user
        ).first()

        if existing_request:
            if existing_request.status == 'pending':
                return JsonResponse({
                    'success': False,
                    'message': 'Запрос уже отправлен и ожидает ответа'
                })
            elif existing_request.status == 'accepted':
                return JsonResponse({
                    'success': False,
                    'message': 'Вы уже друзья с этим пользователем'
                })
            elif existing_request.status == 'rejected':
                # Обновляем отклоненный запрос
                existing_request.status = 'pending'
                existing_request.save()
                return JsonResponse({
                    'success': True,
                    'message': 'Запрос отправлен повторно'
                })

        # Проверяем, не отправил ли нам запрос этот пользователь
        reverse_request = FriendRequest.objects.filter(
            from_user=to_user,
            to_user=request.user,
            status='pending'
        ).first()

        if reverse_request:
            return JsonResponse({
                'success': False,
                'message': 'Этот пользователь уже отправил вам запрос на дружбу'
            })

        # Создаем новый запрос
        friend_request = FriendRequest.objects.create(
            from_user=request.user,
            to_user=to_user,
            status='pending'
        )

        return JsonResponse({
            'success': True,
            'message': 'Запрос на дружбу отправлен'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Ошибка: {str(e)}'
        })


@login_required
@require_POST
def accept_friend_request(request, request_id):
    """Принять заявку в друзья"""
    try:
        friend_request = get_object_or_404(
            FriendRequest,
            id=request_id,
            to_user=request.user,
            status='pending'
        )

        # Создаем дружбу
        Friendship.objects.create(
            user1=friend_request.from_user,
            user2=friend_request.to_user
        )

        # Обновляем статус заявки
        friend_request.status = 'accepted'
        friend_request.save()

        return JsonResponse({
            'success': True,
            'message': f'Вы теперь друзья с {friend_request.from_user.username}'
        })

    except Exception:
        return JsonResponse({
            'success': False,
            'message': 'Заявка не найдена'
        })


@login_required
@require_POST
def reject_friend_request(request, request_id):
    """Отклонить заявку в друзья"""
    try:
        friend_request = get_object_or_404(
            FriendRequest,
            id=request_id,
            to_user=request.user,
            status='pending'
        )

        friend_request.status = 'rejected'
        friend_request.save()

        return JsonResponse({
            'success': True,
            'message': 'Заявка отклонена'
        })

    except Exception:
        return JsonResponse({
            'success': False,
            'message': 'Заявка не найдена'
        })


@login_required
@require_POST
def remove_friend(request, user_id):
    """Удалить из друзей"""
    try:
        friend = get_object_or_404(User, id=user_id)

        # Удаляем дружбу в обе стороны
        Friendship.objects.filter(
            (Q(user1=request.user) & Q(user2=friend)) |
            (Q(user1=friend) & Q(user2=request.user))
        ).delete()

        return JsonResponse({
            'success': True,
            'message': f'Пользователь {friend.username} удален из друзей'
        })

    except Exception:
        return JsonResponse({
            'success': False,
            'message': 'Пользователь не найден'
        })


# ========== СООБЩЕНИЯ ==========
@login_required
def messages_page(request):
    """Страница со списком бесед"""
    # Получаем все беседы пользователя
    conversations = Conversation.objects.filter(
        participants=request.user
    ).annotate(
        last_message_time=Max('messages__created_at'),
        unread_count=Count('messages', filter=Q(messages__is_read=False) & ~Q(messages__sender=request.user))
    ).order_by('-last_message_time')

    # Добавляем информацию о каждом собеседнике
    for conv in conversations:
        conv.other_user = conv.get_other_participant(request.user)
        conv.last_message = conv.get_last_message()

        # Получаем профиль собеседника
        try:
            conv.other_user.profile = Profile.objects.get(user=conv.other_user)
        except Profile.DoesNotExist:
            conv.other_user.profile = Profile.objects.create(user=conv.other_user)

    context = {
        'title': 'Сообщения',
        'conversations': conversations,
        'unread_total': sum(conv.unread_count for conv in conversations)
    }
    return render(request, 'main/messages.html', context)


@login_required
def conversation(request, user_id):
    """Страница конкретной беседы"""
    try:
        other_user = User.objects.get(id=user_id)

        # Находим или создаем беседу
        conversation_obj = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=other_user
        ).distinct().first()

        if not conversation_obj:
            conversation_obj = Conversation.objects.create()
            conversation_obj.participants.add(request.user, other_user)

        # Получаем все сообщения в беседе
        messages_list = Message.objects.filter(
            conversation=conversation_obj
        ).select_related('sender').order_by('created_at')

        # Помечаем сообщения от другого пользователя как прочитанные
        unread_messages = messages_list.filter(
            sender=other_user,
            is_read=False
        )
        for msg in unread_messages:
            msg.mark_as_read()

        # Получаем профиль собеседника
        try:
            other_user.profile = Profile.objects.get(user=other_user)
        except Profile.DoesNotExist:
            other_user.profile = Profile.objects.create(user=other_user)

        context = {
            'title': f'Чат с {other_user.username}',
            'conversation': conversation_obj,
            'other_user': other_user,
            'messages': messages_list,
        }
        return render(request, 'main/conversation.html', context)

    except User.DoesNotExist:
        django_messages.error(request, 'Пользователь не найден')
        return redirect('messages_page')


@login_required
@require_POST
def send_message(request, user_id):
    """Отправить сообщение (AJAX)"""
    try:
        other_user = User.objects.get(id=user_id)
        text = request.POST.get('text', '').strip()

        if not text:
            return JsonResponse({'success': False, 'error': 'Сообщение не может быть пустым'})

        # Находим или создаем беседу
        conversation_obj = Conversation.objects.filter(
            participants=request.user
        ).filter(
            participants=other_user
        ).distinct().first()

        if not conversation_obj:
            conversation_obj = Conversation.objects.create()
            conversation_obj.participants.add(request.user, other_user)

        # Создаем сообщение
        message = Message.objects.create(
            conversation=conversation_obj,
            sender=request.user,
            text=text
        )

        # Обновляем время последнего сообщения в беседе
        conversation_obj.save()

        return JsonResponse({
            'success': True,
            'message_id': message.id,
            'text': text,
            'created_at': message.created_at.strftime('%H:%M'),
            'sender_username': request.user.username,
            'sender_avatar': request.user.profile.avatar.url if hasattr(request.user,
                                                                        'profile') and request.user.profile.avatar else ''
        })

    except User.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Пользователь не найден'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def get_new_messages(request, conversation_id, last_message_id):
    """Получить новые сообщения (AJAX)"""
    try:
        conversation_obj = Conversation.objects.get(
            id=conversation_id,
            participants=request.user
        )

        # Получаем сообщения, созданные после last_message_id
        new_messages = Message.objects.filter(
            conversation=conversation_obj,
            id__gt=last_message_id
        ).select_related('sender').order_by('created_at')

        # Помечаем сообщения от другого пользователя как прочитанные
        other_user = conversation_obj.get_other_participant(request.user)
        for msg in new_messages.filter(sender=other_user):
            msg.mark_as_read()

        messages_data = []
        for msg in new_messages:
            messages_data.append({
                'id': msg.id,
                'text': msg.text,
                'sender_id': msg.sender.id,
                'sender_username': msg.sender.username,
                'is_own': msg.sender == request.user,
                'created_at': msg.created_at.strftime('%H:%M'),
                'avatar': msg.sender.profile.avatar.url if hasattr(msg.sender,
                                                                   'profile') and msg.sender.profile.avatar else ''
            })

        return JsonResponse({
            'success': True,
            'messages': messages_data,
            'count': len(messages_data)
        })

    except Conversation.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Беседа не найдена'})


@login_required
def start_conversation(request, user_id):
    """Начать новую беседу"""
    try:
        other_user = User.objects.get(id=user_id)
        return redirect('conversation', user_id=user_id)
    except User.DoesNotExist:
        django_messages.error(request, 'Пользователь не найден')
        return redirect('messages_page')


# ========== ДРУГИЕ СТРАНИЦЫ ==========
@login_required
def notifications(request):
    return render(request, 'main/notifications.html', {'title': 'Уведомления'})


@login_required
def search_page(request):
    return render(request, 'main/search.html', {'title': 'Поиск'})


def custom_404_view(request, exception=None):
    """Кастомная страница 404"""
    return render(request, 'main/404.html', status=404)