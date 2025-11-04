"""
Email notification utilities for attestations
"""
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags


def send_attestation_assignment_email(attestation):
    """
    Send email notification when a policy is assigned to a staff member
    """
    subject = f'New Policy Assignment: {attestation.policy.policy_name}'
    
    context = {
        'staff_name': attestation.staff_member.name,
        'policy_number': attestation.policy.policy_number,
        'policy_name': attestation.policy.policy_name,
        'assigned_date': attestation.assigned_date,
        'due_date': attestation.due_date,
        'days_to_complete': (attestation.due_date - attestation.assigned_date).days,
    }
    
    # Create plain text message
    message = f"""
Dear {context['staff_name']},

You have been assigned a new policy to review and acknowledge:

Policy: {context['policy_number']} - {context['policy_name']}
Assigned Date: {context['assigned_date']}
Due Date: {context['due_date']}
Days to Complete: {context['days_to_complete']} days

Please log in to the Policy Tracker system to review and acknowledge this policy before the due date.

Important: Failure to acknowledge policies by the due date may result in compliance issues.

Thank you for your cooperation.

Best regards,
Compliance Team
Centenary Bank
    """.strip()
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[attestation.staff_member.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def send_attestation_reminder_email(attestation):
    """
    Send reminder email for pending attestations
    """
    subject = f'Reminder: Policy Acknowledgment Due Soon - {attestation.policy.policy_name}'
    
    days_remaining = attestation.days_until_due
    urgency = "URGENT" if days_remaining <= 3 else ""
    
    context = {
        'staff_name': attestation.staff_member.name,
        'policy_number': attestation.policy.policy_number,
        'policy_name': attestation.policy.policy_name,
        'due_date': attestation.due_date,
        'days_remaining': days_remaining,
        'urgency': urgency,
    }
    
    message = f"""
Dear {context['staff_name']},

{urgency} REMINDER: You have a pending policy acknowledgment that is due soon.

Policy: {context['policy_number']} - {context['policy_name']}
Due Date: {context['due_date']}
Days Remaining: {context['days_remaining']} days

Please log in to the Policy Tracker system to review and acknowledge this policy as soon as possible.

This is an automated reminder to help you stay compliant.

Best regards,
Compliance Team
Centenary Bank
    """.strip()
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[attestation.staff_member.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending reminder email: {e}")
        return False


def send_attestation_overdue_email(attestation):
    """
    Send notification when an attestation becomes overdue
    """
    subject = f'OVERDUE: Policy Acknowledgment Required - {attestation.policy.policy_name}'
    
    days_overdue = abs(attestation.days_until_due)
    
    context = {
        'staff_name': attestation.staff_member.name,
        'policy_number': attestation.policy.policy_number,
        'policy_name': attestation.policy.policy_name,
        'due_date': attestation.due_date,
        'days_overdue': days_overdue,
    }
    
    message = f"""
Dear {context['staff_name']},

URGENT: Your policy acknowledgment is now OVERDUE.

Policy: {context['policy_number']} - {context['policy_name']}
Original Due Date: {context['due_date']}
Days Overdue: {context['days_overdue']} days

Please log in to the Policy Tracker system and acknowledge this policy IMMEDIATELY to avoid further compliance issues.

Your immediate attention to this matter is required.

Best regards,
Compliance Team
Centenary Bank
    """.strip()
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[attestation.staff_member.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending overdue email: {e}")
        return False


def send_attestation_completion_confirmation(attestation):
    """
    Send confirmation email when a staff member completes an attestation
    """
    subject = f'Confirmation: Policy Acknowledged - {attestation.policy.policy_name}'
    
    context = {
        'staff_name': attestation.staff_member.name,
        'policy_number': attestation.policy.policy_number,
        'policy_name': attestation.policy.policy_name,
        'completed_date': attestation.completed_date,
    }
    
    message = f"""
Dear {context['staff_name']},

Thank you for acknowledging the following policy:

Policy: {context['policy_number']} - {context['policy_name']}
Acknowledged Date: {context['completed_date']}

Your acknowledgment has been recorded in our compliance system. You can view your certificate in the Policy Tracker system.

Thank you for your compliance and cooperation.

Best regards,
Compliance Team
Centenary Bank
    """.strip()
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[attestation.staff_member.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending confirmation email: {e}")
        return False


def send_bulk_assignment_summary(staff_count, policy_name, admin_email):
    """
    Send summary email to admin after bulk assignment
    """
    subject = f'Bulk Assignment Completed: {policy_name}'
    
    message = f"""
Bulk Policy Assignment Summary

Policy: {policy_name}
Number of Staff Assigned: {staff_count}

All selected staff members have been notified via email about their new policy assignment.

Best regards,
Policy Tracker System
    """.strip()
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[admin_email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending bulk summary email: {e}")
        return False
