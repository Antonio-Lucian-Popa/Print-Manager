from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from .models import Ticket, Printer, PrinterHistory

User = get_user_model()

@receiver(post_save, sender=Ticket)
def notify_admins_on_new_ticket(sender, instance: Ticket, created, **kwargs):
    if not created:
        return
    admins = User.objects.filter(role="ADMIN").values_list("email", flat=True)
    subject = f"[Imprimante] Cerere nouă #{instance.pk}"
    body = (
        f"User: {instance.created_by.get_full_name() or instance.created_by.username}\n"
        f"Tip: {instance.get_category_display()}\n"
        f"Imprimantă: {instance.printer} (Dept: {instance.printer.department})\n"
        f"Mesaj: {instance.message}\n"
    )
    if admins:
        send_mail(subject, body, None, list(admins), fail_silently=True)

@receiver(post_save, sender=Printer)
def log_printer_create_update(sender, instance: Printer, created, **kwargs):
    # acest semnal doar marchează CREATE; UPDATE-urile detaliate le logăm în view (ca să avem 'changed_by')
    if created:
        PrinterHistory.objects.create(printer=instance, action=PrinterHistory.Action.CREATE)
