
from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Locality(models.Model):
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class PG(models.Model):

    GENDER_CHOICES = [
        ('Boys', 'Boys'),
        ('Girls', 'Girls'),
        ('Any', 'Any'),
    ]

    name = models.CharField(max_length=100)
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE)
    monthly_rent = models.IntegerField()
    gender_type = models.CharField(max_length=10, choices=GENDER_CHOICES)
    available_beds = models.IntegerField()
    photo = models.ImageField(upload_to='pg_photos/', blank=True)
    owner = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return self.name


class Booking(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]

    tenant = models.ForeignKey(User, on_delete=models.CASCADE)
    pg = models.ForeignKey(PG, on_delete=models.CASCADE)
    token_amount = models.PositiveIntegerField(default=1000)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    stripe_session_id = models.CharField(max_length=255, blank=True)
    razorpay_order_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.tenant.username + " - " + self.pg.name