from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class ApiKey(models.Model):
    key = models.CharField(max_length=100, unique=True)
    can_list_products = models.BooleanField(default=False)
    can_create_product = models.BooleanField(default=False)
    can_update_product = models.BooleanField(default=False)
    can_view_most_expensive = models.BooleanField(default=False)

    def __str__(self):
        return self.key
