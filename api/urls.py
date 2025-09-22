from rest_framework.routers import DefaultRouter
from .views import PrinterViewSet, TicketViewSet

router = DefaultRouter()
router.register(r"printers", PrinterViewSet, basename="printer")
router.register(r"tickets", TicketViewSet, basename="ticket")
urlpatterns = router.urls
