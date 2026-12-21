from django.http import HttpResponse

from django.conf import settings

# Silk only works when its middleware is on (see docs/07-performance-testing.md).
# When it is off, this does nothing, so the pages still work.
if 'silk.middleware.SilkyMiddleware' in settings.MIDDLEWARE:
    from silk.profiling.profiler import silk_profile
else:
    def silk_profile(name=None):
        return lambda function: function


from store.models import Product


@silk_profile(name='slow_products')
def slow_products(request):
    # SLOW: product.collection runs one extra query for every product (the N+1 problem)
    lines = []
    for product in Product.objects.all()[:100]:
        lines.append(f'{product.title} - {product.collection.title}')
    return HttpResponse('\n'.join(lines), content_type='text/plain')


@silk_profile(name='fast_products')
def fast_products(request):
    # FAST: select_related gets the collection in the same single query
    lines = []
    for product in Product.objects.select_related('collection')[:100]:
        lines.append(f'{product.title} - {product.collection.title}')
    return HttpResponse('\n'.join(lines), content_type='text/plain')
