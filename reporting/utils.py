"""
Utility functions for report generation and export
"""
import os
import csv
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
from django.db.models import Count, Q, Avg

from policies.models import Policy
from attestations.models import Attestation, StaffMember
from obligations.models import Obligation


def generate_policy_expiry_report(date_from=None, date_to=None, division=None):
    """Generate report for policies expiring within date range"""
    queryset = Policy.objects.all()
    
    if division:
        queryset = queryset.filter(division=division)
    
    today = timezone.now().date()
    
    # Default to next 90 days if no dates provided
    if not date_from:
        date_from = today
    if not date_to:
        date_to = today + timedelta(days=90)
    
    queryset = queryset.filter(
        expiry_date__gte=date_from,
        expiry_date__lte=date_to
    ).order_by('expiry_date')
    
    data = []
    for policy in queryset:
        days_to_expiry = (policy.expiry_date - today).days
        data.append({
            'Policy Number': policy.policy_number,
            'Policy Name': policy.policy_name,
            'Division': policy.get_division_display(),
            'Status': policy.get_status_display(),
            'Expiry Date': policy.expiry_date.strftime('%Y-%m-%d'),
            'Days to Expiry': days_to_expiry,
            'Expiry Status': policy.category_for_time_to_expire,
            'Owner': policy.owner,
            'Total Employees': policy.total_employees,
            'Acknowledged By': policy.acknowledged_by,
            'Acknowledgment Rate': f"{policy.acknowledgment_rate}%",
        })
    
    return data


def generate_policy_acknowledgment_report(division=None):
    """Generate report on policy acknowledgment rates"""
    queryset = Policy.objects.filter(status='active')
    
    if division:
        queryset = queryset.filter(division=division)
    
    data = []
    for policy in queryset:
        data.append({
            'Policy Number': policy.policy_number,
            'Policy Name': policy.policy_name,
            'Division': policy.get_division_display(),
            'Total Employees': policy.total_employees,
            'Acknowledged By': policy.acknowledged_by,
            'Pending': policy.total_employees - policy.acknowledged_by,
            'Acknowledgment Rate': f"{policy.acknowledgment_rate}%",
            'Creation Date': policy.date_of_creation.strftime('%Y-%m-%d'),
            'Owner': policy.owner,
        })
    
    return data


def generate_attestation_report(date_from=None, date_to=None):
    """Generate attestation completion report"""
    queryset = Attestation.objects.all()
    
    if date_from:
        queryset = queryset.filter(assigned_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(assigned_date__lte=date_to)
    
    data = []
    for attestation in queryset:
        completion_time = None
        if attestation.completed_date and attestation.assigned_date:
            completion_time = (attestation.completed_date - attestation.assigned_date).days
        
        data.append({
            'Staff Member': attestation.staff_member.name,
            'Email': attestation.staff_member.email,
            'Department': attestation.staff_member.get_department_display(),
            'Policy': attestation.policy.policy_name,
            'Status': attestation.get_status_display(),
            'Assigned Date': attestation.assigned_date.strftime('%Y-%m-%d'),
            'Due Date': attestation.due_date.strftime('%Y-%m-%d'),
            'Completed Date': attestation.completed_date.strftime('%Y-%m-%d') if attestation.completed_date else 'N/A',
            'Completion Time (days)': completion_time if completion_time else 'N/A',
            'Reminders Sent': attestation.reminders_sent,
        })
    
    return data


def generate_obligation_report(date_from=None, date_to=None):
    """Generate obligations compliance report"""
    queryset = Obligation.objects.all()
    
    if date_from:
        queryset = queryset.filter(due_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(due_date__lte=date_to)
    
    data = []
    today = timezone.now().date()
    
    for obligation in queryset:
        days_to_due = (obligation.due_date - today).days if obligation.due_date >= today else 0
        
        data.append({
            'Title': obligation.title,
            'Category': obligation.get_category_display(),
            'Priority': obligation.get_priority_display(),
            'Status': obligation.get_status_display(),
            'Owner': obligation.owner,
            'Assigned To': obligation.assigned_to,
            'Frequency': obligation.get_frequency_display(),
            'Due Date': obligation.due_date.strftime('%Y-%m-%d'),
            'Days to Due': days_to_due,
            'Completed Date': obligation.completed_date.strftime('%Y-%m-%d') if obligation.completed_date else 'N/A',
            'Next Due Date': obligation.next_due_date.strftime('%Y-%m-%d') if obligation.next_due_date else 'N/A',
        })
    
    return data


def generate_comprehensive_report():
    """Generate comprehensive system report with all key metrics"""
    today = timezone.now().date()
    
    # Policy metrics
    total_policies = Policy.objects.count()
    active_policies = Policy.objects.filter(status='active').count()
    expiring_soon = Policy.objects.filter(
        expiry_date__lte=today + timedelta(days=90)
    ).count()
    expired_policies = Policy.objects.filter(expiry_date__lt=today).count()
    
    # Attestation metrics
    total_attestations = Attestation.objects.count()
    completed_attestations = Attestation.objects.filter(status='completed').count()
    pending_attestations = Attestation.objects.filter(status='pending').count()
    overdue_attestations = Attestation.objects.filter(status='overdue').count()
    
    # Obligation metrics
    total_obligations = Obligation.objects.count()
    completed_obligations = Obligation.objects.filter(status='completed').count()
    pending_obligations = Obligation.objects.filter(status='pending').count()
    overdue_obligations = Obligation.objects.filter(status='overdue').count()
    
    # Staff metrics
    total_staff = StaffMember.objects.count()
    
    data = [{
        'Metric': 'Total Policies',
        'Value': total_policies,
        'Category': 'Policies'
    }, {
        'Metric': 'Active Policies',
        'Value': active_policies,
        'Category': 'Policies'
    }, {
        'Metric': 'Expiring Soon (90 days)',
        'Value': expiring_soon,
        'Category': 'Policies'
    }, {
        'Metric': 'Expired Policies',
        'Value': expired_policies,
        'Category': 'Policies'
    }, {
        'Metric': 'Total Attestations',
        'Value': total_attestations,
        'Category': 'Attestations'
    }, {
        'Metric': 'Completed Attestations',
        'Value': completed_attestations,
        'Category': 'Attestations'
    }, {
        'Metric': 'Pending Attestations',
        'Value': pending_attestations,
        'Category': 'Attestations'
    }, {
        'Metric': 'Overdue Attestations',
        'Value': overdue_attestations,
        'Category': 'Attestations'
    }, {
        'Metric': 'Total Obligations',
        'Value': total_obligations,
        'Category': 'Obligations'
    }, {
        'Metric': 'Completed Obligations',
        'Value': completed_obligations,
        'Category': 'Obligations'
    }, {
        'Metric': 'Pending Obligations',
        'Value': pending_obligations,
        'Category': 'Obligations'
    }, {
        'Metric': 'Overdue Obligations',
        'Value': overdue_obligations,
        'Category': 'Obligations'
    }, {
        'Metric': 'Total Staff Members',
        'Value': total_staff,
        'Category': 'Staff'
    }]
    
    return data


def export_to_csv(data, report_type, report_id):
    """Export data to CSV format"""
    # Create reports directory if it doesn't exist
    reports_dir = os.path.join(settings.MEDIA_ROOT, 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    
    # Generate filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{report_type}_{report_id}_{timestamp}.csv"
    filepath = os.path.join(reports_dir, filename)
    
    # Write CSV
    if data:
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
    
    return f"reports/{filename}"


def export_to_excel(data, report_type, report_id):
    """Export data to Excel format"""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        
        # Create reports directory
        reports_dir = os.path.join(settings.MEDIA_ROOT, 'reports')
        os.makedirs(reports_dir, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{report_type}_{report_id}_{timestamp}.xlsx"
        filepath = os.path.join(reports_dir, filename)
        
        # Create workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = report_type.replace('_', ' ').title()
        
        if data:
            # Write headers
            headers = list(data[0].keys())
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Write data
            for row_idx, row_data in enumerate(data, 2):
                for col_idx, header in enumerate(headers, 1):
                    ws.cell(row=row_idx, column=col_idx, value=row_data[header])
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value)
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
        
        wb.save(filepath)
        return f"reports/{filename}"
        
    except ImportError:
        # Fall back to CSV if openpyxl not available
        return export_to_csv(data, report_type, report_id)


def export_to_pdf(data, report_type, report_id):
    """Export data to PDF format"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, landscape
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        
        # Create reports directory
        reports_dir = os.path.join(settings.MEDIA_ROOT, 'reports')
        os.makedirs(reports_dir, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{report_type}_{report_id}_{timestamp}.pdf"
        filepath = os.path.join(reports_dir, filename)
        
        # Create PDF
        doc = SimpleDocTemplate(filepath, pagesize=landscape(letter))
        elements = []
        
        # Add title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#366092'),
            spaceAfter=30,
            alignment=1  # Center
        )
        title = Paragraph(report_type.replace('_', ' ').title(), title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        if data:
            # Prepare table data
            headers = list(data[0].keys())
            table_data = [headers]
            
            for row in data:
                table_data.append([str(row[h]) for h in headers])
            
            # Create table
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            
            elements.append(table)
        
        # Add footer with generation date
        footer = Paragraph(
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles['Normal']
        )
        elements.append(Spacer(1, 0.3*inch))
        elements.append(footer)
        
        doc.build(elements)
        return f"reports/{filename}"
        
    except ImportError:
        # Fall back to CSV if reportlab not available
        return export_to_csv(data, report_type, report_id)
