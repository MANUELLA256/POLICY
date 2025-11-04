from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.db.models import Count, Q, Avg
from datetime import datetime, timedelta
import csv
import json

from policies.models import Policy
from attestations.models import Attestation, StaffMember
from obligations.models import Obligation
from .models import Report, ScheduledReport
from .utils import (
    generate_policy_expiry_report,
    generate_policy_acknowledgment_report,
    generate_attestation_report,
    generate_obligation_report,
    generate_comprehensive_report,
    export_to_csv,
    export_to_excel,
    export_to_pdf
)


@login_required
def reports_dashboard(request):
    """Main reporting dashboard"""
    context = {
        'total_reports': Report.objects.count(),
        'recent_reports': Report.objects.all()[:10],
        'scheduled_reports': ScheduledReport.objects.filter(is_active=True),
        'report_types': Report.REPORT_TYPE_CHOICES,
        'format_types': Report.FORMAT_CHOICES,
    }
    return render(request, 'reporting/dashboard.html', context)


@login_required
def generate_report(request):
    """Generate a new report"""
    if request.method == 'POST':
        report_type = request.POST.get('report_type')
        format_type = request.POST.get('format', 'pdf')
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')
        division = request.POST.get('division', '')
        
        # Create report record
        report = Report.objects.create(
            title=f"{dict(Report.REPORT_TYPE_CHOICES)[report_type]} - {timezone.now().strftime('%Y-%m-%d')}",
            report_type=report_type,
            format=format_type,
            status='processing',
            date_from=date_from if date_from else None,
            date_to=date_to if date_to else None,
            division=division,
            generated_by=request.user if request.user.is_authenticated else None,
        )
        
        try:
            # Generate report data based on type
            if report_type == 'policy_expiry':
                data = generate_policy_expiry_report(date_from, date_to, division)
            elif report_type == 'policy_acknowledgment':
                data = generate_policy_acknowledgment_report(division)
            elif report_type == 'policy_status':
                data = generate_policy_status_report(division)
            elif report_type == 'attestation_completion':
                data = generate_attestation_report(date_from, date_to)
            elif report_type == 'attestation_pending':
                data = generate_pending_attestation_report()
            elif report_type == 'obligation_compliance':
                data = generate_obligation_report(date_from, date_to)
            elif report_type == 'obligation_deadline':
                data = generate_obligation_deadline_report()
            elif report_type == 'comprehensive':
                data = generate_comprehensive_report()
            else:
                raise ValueError("Invalid report type")
            
            report.total_records = len(data)
            
            # Export based on format
            if format_type == 'csv':
                file_path = export_to_csv(data, report_type, report.id)
            elif format_type == 'excel':
                file_path = export_to_excel(data, report_type, report.id)
            elif format_type == 'pdf':
                file_path = export_to_pdf(data, report_type, report.id)
            else:
                file_path = export_to_csv(data, report_type, report.id)
            
            report.file_path = file_path
            report.status = 'completed'
            report.completed_at = timezone.now()
            report.save()
            
            messages.success(request, 'Report generated successfully!')
            return redirect('reporting:download_report', report_id=report.id)
            
        except Exception as e:
            report.status = 'failed'
            report.notes = str(e)
            report.save()
            messages.error(request, f'Failed to generate report: {str(e)}')
            return redirect('reporting:dashboard')
    
    context = {
        'report_types': Report.REPORT_TYPE_CHOICES,
        'format_types': Report.FORMAT_CHOICES,
        'divisions': Policy.DIVISION_CHOICES,
    }
    return render(request, 'reporting/generate.html', context)


@login_required
def download_report(request, report_id):
    """Download a generated report"""
    report = get_object_or_404(Report, id=report_id)
    
    if report.status != 'completed':
        messages.error(request, 'Report is not ready for download')
        return redirect('reporting:dashboard')
    
    if not report.file_path:
        messages.error(request, 'Report file not found')
        return redirect('reporting:dashboard')
    
    try:
        with open(report.file_path.path, 'rb') as f:
            response = HttpResponse(f.read())
            
        if report.format == 'pdf':
            response['Content-Type'] = 'application/pdf'
        elif report.format == 'excel':
            response['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        elif report.format == 'csv':
            response['Content-Type'] = 'text/csv'
        else:
            response['Content-Type'] = 'application/octet-stream'
        
        filename = f"{report.title}.{report.format}"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
    except Exception as e:
        messages.error(request, f'Error downloading report: {str(e)}')
        return redirect('reporting:dashboard')


@login_required
def report_analytics(request):
    """Display analytics and insights"""
    # Policy analytics
    total_policies = Policy.objects.count()
    active_policies = Policy.objects.filter(status='active').count()
    expiring_soon = Policy.objects.filter(
        expiry_date__lte=timezone.now().date() + timedelta(days=90)
    ).count()
    
    # Attestation analytics
    total_attestations = Attestation.objects.count()
    completed_attestations = Attestation.objects.filter(status='completed').count()
    pending_attestations = Attestation.objects.filter(status='pending').count()
    
    # Obligation analytics
    total_obligations = Obligation.objects.count()
    completed_obligations = Obligation.objects.filter(status='completed').count()
    overdue_obligations = Obligation.objects.filter(status='overdue').count()
    
    # Division breakdown
    policies_by_division = Policy.objects.values('division').annotate(
        count=Count('id')
    ).order_by('-count')
    
    context = {
        'total_policies': total_policies,
        'active_policies': active_policies,
        'expiring_soon': expiring_soon,
        'total_attestations': total_attestations,
        'completed_attestations': completed_attestations,
        'pending_attestations': pending_attestations,
        'total_obligations': total_obligations,
        'completed_obligations': completed_obligations,
        'overdue_obligations': overdue_obligations,
        'policies_by_division': policies_by_division,
    }
    
    return render(request, 'reporting/analytics.html', context)


@login_required
def api_report_data(request):
    """API endpoint for report data (for charts/graphs)"""
    report_type = request.GET.get('type', 'policy_status')
    
    if report_type == 'policy_status':
        data = list(Policy.objects.values('status').annotate(count=Count('id')))
    elif report_type == 'attestation_status':
        data = list(Attestation.objects.values('status').annotate(count=Count('id')))
    elif report_type == 'obligation_status':
        data = list(Obligation.objects.values('status').annotate(count=Count('id')))
    elif report_type == 'policy_division':
        data = list(Policy.objects.values('division').annotate(count=Count('id')))
    else:
        data = []
    
    return JsonResponse({'data': data})


# Helper functions for specific report types

def generate_policy_status_report(division=None):
    """Generate policy status report"""
    queryset = Policy.objects.all()
    if division:
        queryset = queryset.filter(division=division)
    
    data = []
    for policy in queryset:
        data.append({
            'Policy Number': policy.policy_number,
            'Policy Name': policy.policy_name,
            'Division': policy.get_division_display(),
            'Status': policy.get_status_display(),
            'Creation Date': policy.date_of_creation,
            'Expiry Date': policy.expiry_date,
            'Owner': policy.owner,
            'Acknowledgment Rate': f"{policy.acknowledgment_rate}%",
        })
    
    return data


def generate_pending_attestation_report():
    """Generate pending attestations report"""
    attestations = Attestation.objects.filter(status='pending')
    
    data = []
    for att in attestations:
        data.append({
            'Staff Member': att.staff_member.name,
            'Email': att.staff_member.email,
            'Department': att.staff_member.get_department_display(),
            'Policy': att.policy.policy_name,
            'Assigned Date': att.assigned_date,
            'Due Date': att.due_date,
            'Days Overdue': (timezone.now().date() - att.due_date).days if timezone.now().date() > att.due_date else 0,
            'Reminders Sent': att.reminders_sent,
        })
    
    return data


def generate_obligation_deadline_report():
    """Generate obligation deadline report"""
    today = timezone.now().date()
    obligations = Obligation.objects.filter(
        due_date__gte=today,
        status__in=['pending', 'in-progress']
    ).order_by('due_date')
    
    data = []
    for obl in obligations:
        days_until_due = (obl.due_date - today).days
        data.append({
            'Title': obl.title,
            'Category': obl.get_category_display(),
            'Priority': obl.get_priority_display(),
            'Status': obl.get_status_display(),
            'Owner': obl.owner,
            'Due Date': obl.due_date,
            'Days Until Due': days_until_due,
            'Frequency': obl.get_frequency_display(),
        })
    
    return data
