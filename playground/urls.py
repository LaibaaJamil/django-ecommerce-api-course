from django.urls import path
from . import views
from . import email_views
from . import task_views
from . import perf_views
from . import cache_views
from . import log_views

urlpatterns = [
    path('hello/', views.say_hello),
    path('email/simple/', email_views.send_simple_email),
    path('email/attachment/', email_views.send_email_with_attachment),
    path('email/template/', email_views.send_templated_email),
    path('task/', task_views.run_background_task),
    path('perf/slow-products/', perf_views.slow_products),
    path('perf/fast-products/', perf_views.fast_products),
    path('cache/slow/', cache_views.slow_api),
    path('cache/low-level/', cache_views.low_level_cache),
    path('cache/view/', cache_views.CachedView.as_view()),
    path('log/', log_views.log_demo),
]
