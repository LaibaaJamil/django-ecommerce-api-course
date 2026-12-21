# How the same API grows: from simple functions to ViewSets

The final code lives in `store/views.py` (ViewSets). This page shows the **earlier, longer ways** to write the same thing.
Reading them helps you understand what a ViewSet does for you. Try them in a scratch file, they are not part of the final project.

## Stage 1: Function-based views
```python
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view()
def product_list(request):
    return Response('ok')

@api_view()
def product_detail(request, id):
    product = get_object_or_404(Product, pk=id)
    serializer = ProductSerializer(product)
    return Response(serializer.data)
```
URLs: `path('products/', views.product_list)` and `path('products/<int:id>/', views.product_detail)`.

## Stage 2: A manual Serializer, custom fields and relationships
```python
class ProductSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=255)
    price = serializers.DecimalField(max_digits=6, decimal_places=2, source='unit_price')  # a different name for a field
    price_with_tax = serializers.SerializerMethodField(method_name='calculate_tax')         # a calculated field
    collection = serializers.PrimaryKeyRelatedField(queryset=Collection.objects.all())      # show a relationship
    # collection = serializers.StringRelatedField()           # show the collection's name
    # collection = CollectionSerializer()                     # show the whole collection

    def calculate_tax(self, product):
        return product.unit_price * Decimal('1.1')
```
For lists, load related rows in one go: `Product.objects.select_related('collection').all()`.

## Stage 3: ModelSerializer, then validation, saving and deleting
```python
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'title', 'slug', 'inventory', 'unit_price', 'price_with_tax', 'collection']

@api_view(['GET', 'POST'])
def product_list(request):
    if request.method == 'GET':
        queryset = Product.objects.select_related('collection').all()
        serializer = ProductSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)
    elif request.method == 'POST':
        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)      # sends a 400 error with details if the data is bad
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['GET', 'PUT', 'DELETE'])
def product_detail(request, id):
    product = get_object_or_404(Product, pk=id)
    if request.method == 'GET':
        return Response(ProductSerializer(product).data)
    elif request.method == 'PUT':
        serializer = ProductSerializer(product, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    elif request.method == 'DELETE':
        if product.orderitems.count() > 0:
            return Response({'error': 'Product cannot be deleted because it is associated with an order item.'},
                            status=status.HTTP_405_METHOD_NOT_ALLOWED)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```
You can also add your own checks: `validate_<field>(self, value)` for one field, or `validate(self, data)` for the whole object.

## Stage 4: Class-based views (APIView)
```python
class ProductList(APIView):
    def get(self, request):
        queryset = Product.objects.select_related('collection').all()
        serializer = ProductSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
```
URL: `path('products/', views.ProductList.as_view())`.

## Stage 5: Generic views (mixins already included)
```python
class ProductList(ListCreateAPIView):
    queryset = Product.objects.select_related('collection').all()
    serializer_class = ProductSerializer

class ProductDetail(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
```
To change the behavior, override a method, for example `get_queryset()`, `get_serializer_context()` or `delete()`.

## Stage 6: ViewSets and Routers (the final code)
```python
class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
```
```python
router = DefaultRouter()
router.register('products', views.ProductViewSet)
urlpatterns = router.urls
```
The router builds `/products/` and `/products/1/` for you, and adds an "API menu" page.

Back to [Lesson 2: The store API](02-rest-api.md)
