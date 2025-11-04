from django.contrib import admin
from .models import Policy, AuditLog, PolicyAcknowledgment


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = (
        'policy_number', 
        'policy_name', 
        'division', 
        'status', 
        'date_of_creation',
        'expiry_date',
        'get_time_to_expiry',
        'get_status_to_expiry',
        'acknowledgment_rate'
    )
    list_filter = ('status', 'division', 'date_of_creation')
    search_fields = ('policy_number', 'policy_name', 'description', 'owner')
    date_hierarchy = 'date_of_creation'
    readonly_fields = ('created_at', 'updated_at', 'get_time_to_expiry_display', 'get_status_category')
    
    fieldsets = (
        ('Policy Information', {
            'fields': ('division', 'policy_number', 'policy_name', 'description')
        }),
        ('Dates', {
            'fields': ('date_of_creation', 'date_of_approval', 'expiry_date')
        }),
        ('Status & Ownership', {
            'fields': ('status', 'owner')
        }),
        ('Acknowledgment Tracking', {
            'fields': ('total_employees', 'acknowledged_by')
        }),
        ('Expiry Information (Read-only)', {
            'fields': ('get_time_to_expiry_display', 'get_status_category'),
            'classes': ('collapse',)
        }),
        ('System Fields', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_time_to_expiry(self, obj):
        """Display time to expiry in months"""
        return f"{obj.time_to_expiry_months} months ({obj.time_to_expiry_days} days)"
    get_time_to_expiry.short_description = 'Time to Expiry'
    
    def get_status_to_expiry(self, obj):
        """Display current status to expiry with color coding"""
        status = obj.current_status_to_expiry
        colors = {
            'expired': 'red',
            'critical': 'orange',
            'warning': 'yellow',
            'normal': 'green'
        }
        color = colors.get(status, 'black')
        return f'<span style="color: {color}; font-weight: bold;">{status.upper()}</span>'
    get_status_to_expiry.short_description = 'Expiry Status'
    get_status_to_expiry.allow_tags = True
    
    def get_time_to_expiry_display(self, obj):
        """Detailed time to expiry information"""
        return f"{obj.time_to_expiry_months} months ({obj.time_to_expiry_days} days)"
    get_time_to_expiry_display.short_description = 'Time to Expiry (Detailed)'
    
    def get_status_category(self, obj):
        """Category for time to expire"""
        return obj.category_for_time_to_expire
    get_status_category.short_description = 'Expiry Category'


@admin.register(PolicyAcknowledgment)
class PolicyAcknowledgmentAdmin(admin.ModelAdmin):
    list_display = ('policy', 'user', 'acknowledged_at')
    list_filter = ('acknowledged_at', 'policy__division')
    search_fields = ('policy__policy_name', 'policy__policy_number', 'user__username', 'user__first_name', 'user__last_name')
    readonly_fields = ('acknowledged_at',)
    date_hierarchy = 'acknowledged_at'


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('policy', 'action', 'user', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('policy__policy_name', 'policy__policy_number', 'user', 'details')
