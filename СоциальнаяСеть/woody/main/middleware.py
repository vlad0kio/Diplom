from django.shortcuts import render
from .models import Profile
from django.utils import timezone

class Handle404Middleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if response.status_code == 404:
            # Если страница не найдена
            return render(request, 'main/404.html', status=404)

        return response


class OnlineStatusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # Обновляем время последней активности
            profile, created = Profile.objects.get_or_create(user=request.user)
            profile.last_seen = timezone.now()

            # Считаем онлайн, если был активен в последние 5 минут
            five_minutes_ago = timezone.now() - timezone.timedelta(minutes=5)
            profile.is_online = (profile.last_seen > five_minutes_ago)
            profile.save()

        return self.get_response(request)