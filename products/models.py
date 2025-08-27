from django.db import models

class category(models.Model):
    name = models.CharField()
    slug = models.SlugField()

    def __str__(self):
         return f"{self.name}  id: {self.id}"
class product(models.Model):
     title = models.CharField()
     slug = models.SlugField()
     description = models.TextField()
     category = models.ForeignKey(category, on_delete=models.CASCADE)
     is_active = models.BooleanField()
     created_at = models.DateTimeField(auto_now_add=True)
     updated_at = models.DateTimeField(auto_now=True)
     price = models.DecimalField(decimal_places=2,max_digits=10)
     stock = models.IntegerField()

     def __str__(self):
          return f"{self.title} type: {self.category}"

class ProductVariant(models.Model):
     product = models.ForeignKey(product, on_delete=models.CASCADE)
     sku = models.CharField(unique=True,max_length=150)
     attributes = models.JSONField(default=dict, blank=True)
     price = models.DecimalField(decimal_places=2,max_digits=10)
     stock = models.IntegerField()
     is_default = models.BooleanField()

     def __str__(self):
          return self.product.title

class productimage(models.Model):
     product = models.ForeignKey(product, on_delete=models.CASCADE)
     image = models.ImageField(upload_to="images")
     alt_text = models.TextField()
     sort_order = models.IntegerField()

     def __str__(self):
          return  self.image.url


     
     

