from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
class Owned(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    created=models.DateTimeField(auto_now_add=True)
    class Meta: abstract=True
class Finding(Owned):
    title=models.CharField(max_length=160)
    severity=models.CharField(max_length=12,choices=[(x,x) for x in ['Critical','High','Medium','Low']])
    asset=models.CharField(max_length=100)
    description=models.TextField(max_length=1000)
    recommendation=models.TextField(max_length=1000)
    status=models.CharField(max_length=20,choices=[(x,x) for x in ['Open','In progress','Resolved']],default='Open')
    notes=models.TextField(max_length=2000,blank=True)
class Alert(Owned):
    title=models.CharField(max_length=160)
    severity=models.CharField(max_length=12,choices=[(x,x) for x in ['High','Medium','Low']])
    source=models.CharField(max_length=100)
    status=models.CharField(max_length=20,choices=[(x,x) for x in ['New','Acknowledged','Escalated','Closed']],default='New')
class Product(models.Model):
    name=models.CharField(max_length=100)
    category=models.CharField(max_length=50)
    price=models.DecimalField(max_digits=8,decimal_places=2)
    image=models.CharField(max_length=100)
    description=models.CharField(max_length=200)
class Order(Owned):
    total=models.DecimalField(max_digits=10,decimal_places=2)
    status=models.CharField(max_length=16,default='Demo placed')
class OrderItem(models.Model):
    order=models.ForeignKey(Order,related_name='items',on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.PROTECT)
    quantity=models.PositiveIntegerField(validators=[MinValueValidator(1),MaxValueValidator(20)])
    unit_price=models.DecimalField(max_digits=8,decimal_places=2)
class Transaction(Owned):
    name=models.CharField(max_length=120)
    kind=models.CharField(max_length=8,choices=[('Income','Income'),('Expense','Expense')])
    amount=models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(Decimal('0.01'))])
    date=models.DateField()
    status=models.CharField(max_length=12,choices=[('Paid','Paid'),('Pending','Pending')],default='Pending')
class Booking(Owned):
    service=models.CharField(max_length=50)
    date=models.DateField()
    start=models.TimeField()
    end=models.TimeField()
    status=models.CharField(max_length=12,default='Confirmed',choices=[('Confirmed','Confirmed'),('Cancelled','Cancelled')])
    class Meta:
        constraints=[models.UniqueConstraint(fields=['owner','date','start'],condition=models.Q(status='Confirmed'),name='unique_confirmed_start')]
