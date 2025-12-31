from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    budget_amount = models.IntegerField()

    def __str__(self):
        return self.budget_amount
