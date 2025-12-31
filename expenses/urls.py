from django.urls import path
from .views import (ExpensesView, WriteExpensesDataCSV, EmailSend, monthly_expenses, monthly_spend, yearly_expenses,
                    yearly_spend)

expenses_path = ExpensesView.as_view()
write_expenses_data = WriteExpensesDataCSV.as_view()
email_send = EmailSend.as_view()

urlpatterns = [
    path('expenses/', expenses_path, name='expenses'),
    path('write_expenses_data/', write_expenses_data, name='write_expenses_data'),
    path('email_send/', email_send, name='email_send'),
    path('monthly_expenses/<int:month>/', monthly_expenses, name='monthly_expenses'),
    path('monthly_spend/<int:month>/', monthly_spend, name='monthly_spend'),
    path('yearly_expenses/<int:year>/', yearly_expenses, name='yearly_expenses'),
    path('yearly_spend/<int:year>/', yearly_spend, name='yearly_spend'),
]
