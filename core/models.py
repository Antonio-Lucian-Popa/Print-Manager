from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    location = models.CharField(max_length=150, blank=True, null=True)  # optional
    # corectează typo: max_length -> max_length
    def __str__(self): return self.name

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Administrator"
        USER = "USER", "Utilizator"
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL)
    def is_admin(self): return self.role == self.Role.ADMIN or self.is_staff

class Printer(models.Model):
    manufacturer = models.CharField(max_length=100)                 # Producător
    model = models.CharField(max_length=100)                        # Model
    serial_number = models.CharField(max_length=100, unique=True)   # Serie
    inventory_number = models.CharField(max_length=50, unique=True) # Nr inventar
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    status = models.CharField(max_length=30, default="OK")          # OK/Service/Defect
    notes = models.TextField(blank=True)

    users = models.ManyToManyField(settings.AUTH_USER_MODEL, through="UserPrinter", blank=True)

    def __str__(self):
        return f"{self.manufacturer} {self.model} ({self.inventory_number})"

class UserPrinter(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    printer = models.ForeignKey(Printer, on_delete=models.CASCADE)
    is_primary = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(auto_now_add=True)
    unassigned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "printer")

class PrinterHistory(models.Model):
    class Action(models.TextChoices):
        CREATE = "CREATE", "Creare"
        UPDATE = "UPDATE", "Actualizare"
        MOVE = "MOVE", "Mutare departament"
        STATUS = "STATUS", "Schimbare status"
        ASSIGN = "ASSIGN", "Asignare utilizator"
        UNASSIGN = "UNASSIGN", "Dezasignare utilizator"
        DELETE = "DELETE", "Ștergere"

    printer = models.ForeignKey(Printer, on_delete=models.CASCADE, related_name="history")
    action = models.CharField(max_length=10, choices=Action.choices)
    old_department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    new_department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    old_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30, blank=True)
    note = models.TextField(blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

class Ticket(models.Model):
    class Category(models.TextChoices):
        CONSUMABLE = "CONSUMABLE", "Consumabile"
        ISSUE = "ISSUE", "Problemă"
    class Status(models.TextChoices):
        OPEN = "OPEN", "Deschis"
        APPROVED = "APPROVED", "Aprobat"
        IN_PROGRESS = "IN_PROGRESS", "În lucru"
        RESOLVED = "RESOLVED", "Rezolvat"
        REJECTED = "REJECTED", "Respins"

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    printer = models.ForeignKey(Printer, on_delete=models.PROTECT)
    category = models.CharField(max_length=12, choices=Category.choices)
    message = models.TextField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self): return f"#{self.pk} {self.category} - {self.printer}"
