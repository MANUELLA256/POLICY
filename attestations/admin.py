from django.contrib import admin
from .models import StaffMember, Attestation, AttestationCertificate


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'role')
    list_filter = ('department',)
    search_fields = ('name', 'email')


@admin.register(Attestation)
class AttestationAdmin(admin.ModelAdmin):
    list_display = ('policy', 'staff_member', 'status', 'assigned_date', 'due_date', 'completed_date')
    list_filter = ('status', 'assigned_date', 'due_date')
    search_fields = ('policy__title', 'staff_member__name')


@admin.register(AttestationCertificate)
class AttestationCertificateAdmin(admin.ModelAdmin):
    list_display = ('attestation', 'issued_date', 'expiry_date')
    search_fields = ('attestation__staff_member__name', 'attestation__policy__title')
