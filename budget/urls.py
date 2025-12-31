from .views import BudgetViewset
from django.urls import path

budget_url = BudgetViewset.as_view()

urlpatterns = [
    path('budget/', budget_url, name='budget_url'),
]
