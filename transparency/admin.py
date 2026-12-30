from django.contrib import admin
from .models import BudgetRecord


@admin.register(BudgetRecord)
class BudgetRecordAdmin(admin.ModelAdmin):
    list_display = ("title", "mahalla", "kind", "amount", "date", "source")
    list_filter = ("mahalla", "kind")