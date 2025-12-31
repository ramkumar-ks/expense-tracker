from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Expenses(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    INCOME_CATEGORY_CHOICES = [('salary', 'Salary'), ('rent', 'Rent'), ('deposit', 'Deposit'), ('other', 'Other')]
    income_category = models.CharField(max_length = 50, choices = INCOME_CATEGORY_CHOICES, blank=True)
    amount_earned = models.DecimalField(max_digits = 10, decimal_places = 2, blank=True, default=0)
    CATEGORY_CHOICES = [ ('food', 'Food'), ('travel', 'Travel'), ('rent', 'Rent'), ('education', 'Education'),
                         ('loan', 'Loan'), ('entertainment', 'Entertainment'), ('other', 'Other') ]
    category = models.CharField(max_length = 50, choices = CATEGORY_CHOICES, blank=True)
    amount_spend = models.DecimalField(max_digits = 10, decimal_places = 2, blank=True, default=0)
    total_amount = models.DecimalField(max_digits = 10, decimal_places = 2, blank=True)
    date_of_spent = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.income_category, self.category, self.amount_spend, self.total_amount, self.amount_earned, self.date_of_spent
