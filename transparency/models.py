from django.db import models


class BudgetRecord(models.Model):
    class Kind(models.TextChoices):
        INCOME = "income", "Tushum"
        EXPENSE = "expense", "Xarajat"

    mahalla = models.ForeignKey("places.Mahalla", on_delete=models.PROTECT)
    kind = models.CharField("Turi", max_length=10, choices=Kind.choices)
    title = models.CharField("Nomi", max_length=200)
    amount = models.DecimalField("Summa (so'm)", max_digits=15, decimal_places=2)
    date = models.DateField("Sana")
    source = models.CharField("Rasmiy manba", max_length=300)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.title}: {self.amount}"