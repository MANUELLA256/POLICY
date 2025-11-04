from django.contrib import admin
from .models import Obligation


@admin.register(Obligation)
class ObligationAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'priority', 'status', 'owner', 'due_date', 'frequency')
    list_filter = ('status', 'category', 'priority', 'frequency')
    search_fields = ('title', 'description', 'owner')
    filter_horizontal = ('related_policies',)
    date_hierarchy = 'due_date'
