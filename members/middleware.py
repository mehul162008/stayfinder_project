import time

from django.conf import settings
from django.contrib.auth import logout


class IdleLogoutMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:

            current_time = time.time()

            last_seen = request.session.get('last_seen')

            if last_seen:

                if current_time - last_seen > settings.IDLE_LIMIT_SECONDS:

                    logout(request)

            if request.user.is_authenticated:

                request.session['last_seen'] = current_time

        response = self.get_response(request)

        return response