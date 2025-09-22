from rest_framework import serializers
from core.models import Printer, PrinterHistory, Ticket
from django.contrib.auth import get_user_model

User = get_user_model()

class PrinterSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    class Meta:
        model = Printer
        fields = "__all__"

class PrinterHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.SerializerMethodField()
    def get_changed_by_name(self, obj):
        return obj.changed_by.get_full_name() or obj.changed_by.username if obj.changed_by else None
    class Meta:
        model = PrinterHistory
        fields = "__all__"

class TicketSerializer(serializers.ModelSerializer):
    printer_detail = PrinterSerializer(source="printer", read_only=True)
    created_by_name = serializers.CharField(source="created_by.get_full_name", read_only=True)
    class Meta:
        model = Ticket
        fields = "__all__"
        read_only_fields = ("created_by","status")
    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)
