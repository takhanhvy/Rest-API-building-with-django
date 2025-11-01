import json
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse, FileResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from .models import ApiKey, Product

@csrf_exempt 
def test_json_view(request):
    data = {
        'name': 'John Doe',
        'age': 30,
        'location': 'New York',
        'is_active': True,
    }
    return JsonResponse(data)

@csrf_exempt
def test_json_post_view(request):
    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        username = payload.get("user", "John Doe")

        data = {
            'name': username,
            'age': 30,
            'location': 'New York',
            'is_active': True,
        }
        return JsonResponse(data)

    # si quelqu'un fait un GET sur cet endpoint alors qu'on veut du POST :
    return JsonResponse({"error": "Only POST allowed"}, status=405)


@csrf_exempt
def products_list(request):
    if request.method == "GET":
        if not check_permission(get_api_key_from_request(request), "can_list_products"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        products = Product.objects.all()
        data = []
        for p in products:
            data.append({
                "id": p.id,
                "name": p.name,
                "price": str(p.price),
                "description": p.description,
                "created_at": p.created_at.isoformat(),
                "updated_at": p.updated_at.isoformat(),
            })
        return JsonResponse(data, safe=False)

    return JsonResponse({"error": "Only GET allowed"}, status=405)


@csrf_exempt
def most_expensive_product(request):
    if request.method == "GET":
        if not check_permission(get_api_key_from_request(request), "can_view_most_expensive"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        product = Product.objects.order_by("-price").first()
        if product is None:
            return JsonResponse({"error": "No products"}, status=404)

        data = {
            "id": product.id,
            "name": product.name,
            "price": str(product.price),
            "description": product.description,
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat(),
        }
        return JsonResponse(data)

    return JsonResponse({"error": "Only GET allowed"}, status=405)


@csrf_exempt
def create_product(request):
    if request.method == "POST":
        if not check_permission(get_api_key_from_request(request), "can_create_product"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        try:
            payload = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        name = payload.get("name")
        price = payload.get("price")
        description = payload.get("description", "")

        if name is None or price is None:
            return JsonResponse({"error": "name and price are required"}, status=400)

        product = Product.objects.create(
            name=name,
            price=price,
            description=description
        )

        data = {
            "id": product.id,
            "name": product.name,
            "price": str(product.price),
            "description": product.description,
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat(),
        }
        return JsonResponse(data, status=201)

    return JsonResponse({"error": "Only POST allowed"}, status=405)


@csrf_exempt
def update_product(request, product_id):
    if request.method in ["PUT", "PATCH"]:
        if not check_permission(get_api_key_from_request(request), "can_update_product"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        try:
            payload = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({"error": "Product not found"}, status=404)

        # Mise à jour seulement des champs fournis
        if "name" in payload:
            product.name = payload["name"]
        if "price" in payload:
            product.price = payload["price"]
        if "description" in payload:
            product.description = payload["description"]

        product.save()

        data = {
            "id": product.id,
            "name": product.name,
            "price": str(product.price),
            "description": product.description,
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat(),
        }
        return JsonResponse(data)

    return JsonResponse({"error": "Only PUT/PATCH allowed"}, status=405)


def get_api_key_from_request(request):
    return request.headers.get("X-API-KEY")  # par exemple


def check_permission(api_key_value, permission_field):
    try:
        api_key = ApiKey.objects.get(key=api_key_value)
    except ApiKey.DoesNotExist:
        return False
    return getattr(api_key, permission_field)


def products_list_pagination(request):
    if request.method == "GET":
        if not check_permission(get_api_key_from_request(request), "can_list_products"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        
        try:
            page = int(request.GET.get("page", "1"))
            if page < 1:
                page = 1
        except ValueError:
            page = 1

        page_size = 3
        start = (page - 1) * page_size
        end = start + page_size

        qs = Product.objects.all().order_by("id")
        total = qs.count()

        products = qs[start:end]

        data_products = []
        for p in products:
            data_products.append({
                "id": p.id,
                "name": p.name,
                "price": str(p.price),
                "description": p.description,
                "created_at": p.created_at.isoformat(),
                "updated_at": p.updated_at.isoformat(),
            })

        response = {
            "page": page,
            "page_size": page_size,
            "total_products": total,
            "products": data_products,
            "has_next": end < total,
            "has_prev": start > 0,
        }
        return JsonResponse(response)

    return JsonResponse({"error": "Only GET allowed"}, status=405)


def swagger_schema(request):
    schema_path = Path(settings.BASE_DIR).parent / "docs" / "swagger.yaml"
    if not schema_path.exists():
        return JsonResponse({"error": "Schema not found"}, status=404)
    return FileResponse(schema_path.open("rb"), content_type="application/yaml")


def swagger_ui(request):
    schema_url = request.build_absolute_uri(reverse("swagger_schema"))
    return render(request, "swagger_ui.html", {"schema_url": schema_url})
