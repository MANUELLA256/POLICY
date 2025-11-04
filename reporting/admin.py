from django.contrib import admin
from .models import Report, ScheduledReport


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'report_type',
        'format',
        'status',
        'total_records',
        'generated_by',
        'generated_at',
        'get_file_size_display'
    )
    list_filter = ('report_type', 'format', 'status', 'generated_at')
    search_fields = ('title', 'notes')
    date_hierarchy = 'generated_at'
    readonly_fields = ('generated_at', 'completed_at', 'file_size', 'total_records')
    
    fieldsets = (
        ('Report Information', {
            'fields': ('title', 'report_type', 'format', 'status')
        }),
        ('Filters', {
            'fields': ('date_from', 'date_to', 'division')
        }),
        ('Generation Details', {
            'fields': ('generated_by', 'generated_at', 'completed_at', 'total_records')
        }),
        ('File Information', {
            'fields': ('file_path', 'file_size')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )
    
    def get_file_size_display(self, obj):
        """Display file size in human-readable format"""
        if not obj.file_size:
            return '-'
        
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    get_file_size_display.short_description = 'File Size'


@admin.register(ScheduledReport)
class ScheduledReportAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'report_type',
        'frequency',
        'is_active',
        'next_run',
        'last_run'
    )
    list_filter = ('report_type', 'frequency', 'is_active')
    search_fields = ('name', 'email_recipients')
    
    fieldsets = (
        ('Report Configuration', {
            'fields': ('name', 'report_type', 'format', 'frequency')
        }),
        ('Recipients', {
            'fields': ('email_recipients',)
        }),
        ('Schedule', {
            'fields': ('is_active', 'next_run', 'last_run')
        }),
        ('Filters', {
            'fields': ('division',)
        }),
    )
