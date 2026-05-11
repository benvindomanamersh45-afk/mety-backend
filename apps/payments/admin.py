from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'trip', 'passenger', 'method', 'amount', 'status', 'created_at')
    list_filter = ('method', 'status')
    search_fields = ('passenger__phone', 'transaction_id')
    readonly_fields = ('created_at', 'paid_at')
    
    actions = ['mark_as_paid']
    
    def mark_as_paid(self, request, queryset):
        for payment in queryset:
            payment.mark_as_paid()
        self.message_user(request, f"{queryset.count()} pagamentos marcados como pagos.")
    mark_as_paid.short_description = "Marcar como pagos"
