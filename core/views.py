from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from core.models import Printer, Ticket
from django import forms

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["printer", "category", "message"]
        widgets = {
            "printer": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

@login_required
def user_dashboard(request):
    # utilizatorul vede imprimantele din departamentul lui
    printers = Printer.objects.filter(department=request.user.department)

    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.created_by = request.user
            ticket.save()
            return redirect("user_dashboard")
    else:
        form = TicketForm()

    # filtrăm imprimantele doar din departamentul userului
    form.fields["printer"].queryset = printers

    tickets = Ticket.objects.filter(created_by=request.user).order_by("-created_at")
    return render(request, "user_dashboard.html", {
        "form": form,
        "tickets": tickets,
    })
