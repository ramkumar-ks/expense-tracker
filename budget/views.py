from django.shortcuts import render
from rest_framework.response import Response
from .models import Budget
from expenses.views import get_balance
from .serializers import BudgetSerializer
from rest_framework.decorators import APIView
from rest_framework.permissions import IsAuthenticated
from django.core.mail import EmailMessage
# Create your views here.

class BudgetViewset(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        get_balance_data = get_balance(request)
        print(get_balance_data)
        # serializer = BudgetSerializer(get_balance_data)
        total_amount = get_balance_data.data.get('balance')
        budget_amount = None
        if total_amount:
            user_budget = Budget.objects.filter(user=request.user).all()
            serializer = BudgetSerializer(user_budget, many=True)
            for budget in serializer.data:
                budget_amount = budget.get('budget_amount')
            if total_amount and budget_amount:
                if total_amount > budget_amount:
                    try:
                        message = 'Alert! Your Budget amount exceeds'
                        email = EmailMessage(subject = 'Budget exceeds alert', body = message,
                                             from_email= 'ramkumarks421@gmail.com', to = ['ramkumarks2001@gmail.com'])
                        email.send()
                    except Exception as e:
                        return Response({'Error':'Invalid data'}, status=400)
                    return Response({'Information': message}, status=200)
        return Response({'Information': 'Your are maintaining budget within limit'}, status=200)


    def post(self, request):
        budget_amount = request.data.get('budget_amount')
        user = request.user
        insert_budget, created = Budget.objects.get_or_create(user = user, budget_amount = budget_amount)
        if created:
            return Response({'status':'Budget Added'}, status=201)
        else:
            return Response({'status':'Invalid data'}, status=400)