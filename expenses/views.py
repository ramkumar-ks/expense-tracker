import csv
from io import StringIO
from django.core.mail import EmailMessage
from django.db.models.functions import NullIf, ExtractYear, ExtractMonth
from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import APIView, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from unicodedata import category

from .models import Expenses
from .serializers import ExpensesSerializers
from django.db.models import Sum
from datetime import datetime

class ExpensesView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):

        expenses = Expenses.objects.filter(user=request.user).all()
        serializer = ExpensesSerializers(expenses, many=True)
        last_record = Expenses.objects.filter(user=request.user).order_by('-date_of_spent').first()
        if last_record:
            balance = last_record.total_amount
        else:
            balance = 0
        return Response({'data': serializer.data, 'balance':balance}, status=200)

    def post(self, request):
        request_dict = {}
        type = request.data.get('type')
        if type == 'expenses':
            result = [key for key, _ in Expenses.CATEGORY_CHOICES]
            if request.data.get('category').lower() in result:
                category = request.data.get('category')
            else:
                return Response({'error':'Invalid Category'}, status=status.HTTP_400_BAD_REQUEST)
            amount_spend = request.data.get('amount_spend')
            if category and amount_spend:
                request_dict['category'] = category
                request_dict['amount_spend'] = amount_spend
            else:
                return Response({'error': 'Amount spend is required for expenses'}, status=status.HTTP_400_BAD_REQUEST)
        if request.data.get('type') == 'income':
            result = [key for key, _ in Expenses.INCOME_CATEGORY_CHOICES]
            if request.data.get('income_category').lower() in result:
                category = request.data.get('income_category')
            else:
                return Response({'error':'Invalid Income Category'}, status=status.HTTP_400_BAD_REQUEST)
            amount_earned = request.data.get('amount_earned')
            if category and amount_earned:
                request_dict['income_category'] = category
                request_dict['amount_earned'] = amount_earned
            else:
                return Response({'error': 'Amount earned is required for income'}, status=status.HTTP_400_BAD_REQUEST)

        total_amount_spend = Expenses.objects.filter(user=request.user).aggregate(total=Sum('amount_spend'))['total'] or 0
        total_amount_earned = Expenses.objects.filter(user=request.user).aggregate(total=Sum('amount_earned'))['total'] or 0
        if request_dict.get('amount_earned'):
            total_amount_earned = total_amount_earned + request_dict['amount_earned']
        if request_dict.get('amount_spend'):
            total_amount_spend = total_amount_spend + request_dict['amount_spend']
        total_amount = total_amount_earned - total_amount_spend

        create_expenses, created = Expenses.objects.get_or_create(user=request.user, total_amount = total_amount, **request_dict)
        if created:
            create_expenses.save()
            return Response({**request_dict, 'Balance':total_amount}, status=status.HTTP_201_CREATED)
        else:
            return Response({'error': 'Invalid data'}, status=status.HTTP_400_BAD_REQUEST)

class WriteExpensesDataCSV(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        expenses = Expenses.objects.filter(user=user).all()
        serializer = ExpensesSerializers(expenses, many=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f'{user}_expenses_{timestamp}.csv'
        with open(file_name, 'w', newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(['date_of_spent', 'category', 'income_category', 'amount_earned', 'amount_spend', 'total_amount'])
            for expense in serializer.data:
                writer.writerow([expense.get('date_of_spent'), expense.get('category'), expense.get('income_category'),
                                 expense.get('amount_earned'), expense.get('amount_spend'), expense.get('total_amount')])
        return Response({"File_saved":file_name}, status=status.HTTP_201_CREATED)

    def post(self, request):
        user = request.user
        input_date_str = request.data.get('date')
        expenses = Expenses.objects.filter(user=user, date_of_spent__contains = input_date_str).all()
        serializer = ExpensesSerializers(expenses, many=True)
        return Response(serializer.data)

class EmailSend(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        expenses = Expenses.objects.filter(user=user).all()
        serializer = ExpensesSerializers(expenses, many=True)
        if serializer.data:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_name = f'{user}_expenses_{timestamp}.csv'
            csv_file = StringIO()
            csv_writer = csv.writer(csv_file)
            csv_writer.writerow(['date_of_spent', 'category', 'income_category', 'amount_earned', 'amount_spend', 'total_amount'])
            for expense in serializer.data:
                csv_writer.writerow(
                    [expense.get('date_of_spent'), expense.get('category'), expense.get('income_category'),
                     expense.get('amount_earned'), expense.get('amount_spend'), expense.get('total_amount')])

            try:
                email = EmailMessage(subject="Expenses Report", body="Attached is your expenses report in CSV format.",
                                     from_email="ramkumarks421@gmail.com", to=["ramkumarks2001@gmail.com"])
                email.attach(file_name, csv_file.getvalue(), "text/csv") # Send email
                email.send()
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
            return Response({"File_sent":file_name}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def monthly_expenses(request, month):
    user = request.user
    expenses = Expenses.objects.annotate(month_spent=ExtractMonth('date_of_spent')).filter(user=user,
                                                                                           month_spent = month, income_category__isnull=False).exclude(income_category='')
    serializer = ExpensesSerializers(expenses, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def monthly_spend(request, month):
    user =  request.user
    expenses = Expenses.objects.annotate(month_spent=ExtractMonth('date_of_spent')).filter(user = user, month_spent = month, category__isnull=False).exclude(category='')
    serializer = ExpensesSerializers(expenses, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def yearly_expenses(request, year):
    user = request.user
    expense = Expenses.objects.annotate(yearly_expenses = ExtractYear('date_of_spent')).filter(user=user,
                                                                                               yearly_expenses = year, income_category__is_null=False).exclude(income_category='')
    serializer = ExpensesSerializers(expense, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def yearly_spend(request, year):
    user = request.user
    expense = Expenses.objects.annotate(yearly_spend = ExtractYear('date_of_spent')).filter(user=user,
                                                                                               yearly_spend = year, category__is_null=False).exclude(category='')
    serializer = ExpensesSerializers(expense, many=True)
    return Response(serializer.data)

# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
def get_balance(request):
    user = request.user
    last_record = Expenses.objects.filter(user=user).order_by('-date_of_spent').first()
    # serializer = ExpensesSerializers(last_record, many=False)
    balance = 0
    if last_record:
        balance = last_record.total_amount
    return Response({'balance':balance})