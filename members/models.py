from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    full_name = models.CharField(max_length=100, blank=True)

    phone = models.CharField(max_length=15, blank=True)

    photo = models.ImageField(upload_to='profiles/', blank=True)

    def __str__(self):

        return self.user.username