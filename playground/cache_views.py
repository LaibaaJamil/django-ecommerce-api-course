from time import sleep

from django.core.cache import cache
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework.views import APIView


def call_slow_api():
    # Pretends to be a slow website: it answers after 2 seconds.
    # (In real life this would be requests.get('https://httpbin.org/delay/2').)
    sleep(2)
    return {'url': 'https://httpbin.org/delay/2'}


def slow_api(request):
    # Baseline: no cache, every request waits 2 seconds
    data = call_slow_api()
    return JsonResponse({'source': 'slow api', 'url': data.get('url')})


def low_level_cache(request):
    # Low-level cache API: we save and read the answer ourselves
    key = 'httpbin_result'
    data = cache.get(key)
    if data is None:
        data = call_slow_api()
        cache.set(key, data)  # uses the TIMEOUT from settings (10 minutes)
    return JsonResponse({'source': 'low-level cache', 'url': data.get('url')})


class CachedView(APIView):
    # Caching a whole view: the full response is cached for 5 minutes
    @method_decorator(cache_page(5 * 60))
    def get(self, request):
        data = call_slow_api()
        return JsonResponse({'source': 'cache_page view', 'url': data.get('url')})
