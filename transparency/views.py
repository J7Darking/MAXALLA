from django.db.models import Sum
from django.shortcuts import render
from .models import BudgetRecord


def budget(request):
    records = BudgetRecord.objects.select_related("mahalla")
    totals = {"income": 0, "expense": 0}
    for row in records.values("kind").order_by().annotate(total=Sum("amount")):
        totals[row["kind"]] = float(row["total"])
    return render(request, "transparency/budget.html",
                  {"records": records, "totals": totals, "page": "budget"})