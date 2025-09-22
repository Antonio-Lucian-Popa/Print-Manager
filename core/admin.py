from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Department, Printer, UserPrinter, PrinterHistory, Ticket

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    # câmpuri vizibile în listă
    list_display = ("username", "email", "role", "department", "is_active", "is_staff")
    list_filter = ("role", "department", "is_active", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name")

    # adaugă câmpurile custom în formularul din admin
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Rol & Departament", {"fields": ("role", "department")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Rol & Departament", {"fields": ("role", "department")}),
    )

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "location")
    search_fields = ("name", "location")

class UserPrinterInline(admin.TabularInline):
    model = UserPrinter
    extra = 0

class PrinterHistoryInline(admin.TabularInline):
    model = PrinterHistory
    extra = 0
    can_delete = False
    readonly_fields = ("action","old_department","new_department","old_status","new_status","note","changed_by","created_at")

@admin.register(Printer)
class PrinterAdmin(admin.ModelAdmin):
    list_display = ("manufacturer","model","serial_number","inventory_number","department","status")
    list_filter = ("manufacturer","department","status")
    search_fields = ("serial_number","inventory_number","model","manufacturer")
    inlines = [UserPrinterInline, PrinterHistoryInline]

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id","category","printer","created_by","status","created_at")
    list_filter = ("status","category","printer__department")
    search_fields = ("message","printer__serial_number","created_by__username")
