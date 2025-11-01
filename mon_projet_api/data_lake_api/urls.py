from django.urls import path
from . import views

urlpatterns = [
    path("test_json_view/", views.test_json_view, name="test_json_view"),
    path("test_json_post_view/", views.test_json_post_view, name="test_json_post_view"),
    path("products/", views.products_list, name="products_list"),
    path("products/most_expensive/", views.most_expensive_product, name="most_expensive_product"),
    path("products/create/", views.create_product, name="create_product"),
    path("products/<int:product_id>/update/", views.update_product, name="update_product"),
    path("products/pagination/", views.products_list_pagination, name="products_list_pagination"),
    path("docs/swagger.yaml", views.swagger_schema, name="swagger_schema"),
    path("docs/swagger/", views.swagger_ui, name="swagger_ui"),
]
