from rest_framework import serializers
from .models import Expenses
class ExpensesSerializers(serializers.ModelSerializer):
    class Meta:
        model = Expenses
        fields = ['date_of_spent', 'category', 'income_category', 'amount_earned', 'amount_spend', 'total_amount']
