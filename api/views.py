from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.utils import timezone
from core.models import Printer, PrinterHistory, Department, Ticket
from .serializers import PrinterSerializer, PrinterHistorySerializer, TicketSerializer
from .permissions import IsAuthenticated, IsAdminOnly, IsAdminOrOwnerOrSameDepartment

class PrinterViewSet(viewsets.ModelViewSet):
    queryset = Printer.objects.select_related("department")
    serializer_class = PrinterSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_admin", lambda: False)() or user.is_staff:
            return super().get_queryset()
        return super().get_queryset().filter(department=user.department)

    def perform_create(self, serializer):
        printer = serializer.save()
        PrinterHistory.objects.create(printer=printer, action=PrinterHistory.Action.CREATE, changed_by=self.request.user)

    def perform_update(self, serializer):
        old = self.get_object()
        old_dep = old.department
        old_status = old.status
        printer = serializer.save()
        if old_dep_id := (old_dep.id if old_dep else None) != (printer.department_id if printer.department else None):
            PrinterHistory.objects.create(
                printer=printer,
                action=PrinterHistory.Action.MOVE,
                old_department=old_dep,
                new_department=printer.department,
                changed_by=self.request.user
            )
        if old_status != printer.status:
            PrinterHistory.objects.create(
                printer=printer,
                action=PrinterHistory.Action.STATUS,
                old_status=old_status,
                new_status=printer.status,
                changed_by=self.request.user
            )
        if old_dep_id == (printer.department_id) and old_status == printer.status:
            PrinterHistory.objects.create(printer=printer, action=PrinterHistory.Action.UPDATE, changed_by=self.request.user)

    def perform_destroy(self, instance):
        PrinterHistory.objects.create(printer=instance, action=PrinterHistory.Action.DELETE, changed_by=self.request.user, note="Șters de admin")
        return super().perform_destroy(instance)

    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated])
    def history(self, request, pk=None):
        printer = self.get_object()
        if not (request.user.is_staff or request.user.is_admin() or printer.department_id == request.user.department_id):
            return Response({"detail":"Interzis"}, status=403)
        hist = printer.history.select_related("old_department","new_department","changed_by")
        return Response(PrinterHistorySerializer(hist, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOnly])
    @transaction.atomic
    def swap_department(self, request, pk=None):
        printer = self.get_object()
        new_dep_id = request.data.get("department_id")
        if not new_dep_id:
            return Response({"detail":"department_id lipsă"}, status=400)
        try:
            new_dep = Department.objects.get(id=new_dep_id)
        except Department.DoesNotExist:
            return Response({"detail":"Departament inexistent"}, status=404)
        old_dep = printer.department
        printer.department = new_dep
        printer.save()
        PrinterHistory.objects.create(
            printer=printer, action=PrinterHistory.Action.MOVE,
            old_department=old_dep, new_department=new_dep,
            note=request.data.get("note",""), changed_by=request.user
        )
        return Response(PrinterSerializer(printer).data)

class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.select_related("printer","created_by","printer__department")
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["message","printer__serial_number"]
    ordering = ["-created_at"]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, "is_admin", lambda: False)() or user.is_staff:
            return super().get_queryset()
        return super().get_queryset().filter(created_by=user)

    def perform_create(self, serializer):
        # userul poate raporta doar pe imprimante din departamentul lui (sau pe care e asociat)
        printer = serializer.validated_data["printer"]
        user = self.request.user
        if not (user.is_staff or user.is_admin() or printer.department_id == user.department_id):
            raise PermissionError("Nu poți crea cerere pentru o imprimantă din alt departament.")
        serializer.save(created_by=user)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOnly])
    def change_status(self, request, pk=None):
        ticket = self.get_object()
        status_new = request.data.get("status")
        valid = dict(Ticket.Status.choices)
        if status_new not in valid:
            return Response({"detail":"Status invalid."}, status=400)
        ticket.status = status_new
        ticket.save(update_fields=["status","updated_at"])
        return Response(TicketSerializer(ticket).data)
