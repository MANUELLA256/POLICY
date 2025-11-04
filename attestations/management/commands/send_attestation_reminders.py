"""
Management command to send reminder emails for pending attestations
Run this as a scheduled task (cron job) to send automatic reminders

Usage:
    python manage.py send_attestation_reminders
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from attestations.models import Attestation
from attestations.notifications import (
    send_attestation_reminder_email,
    send_attestation_overdue_email
)


class Command(BaseCommand):
    help = 'Send reminder emails for pending and overdue attestations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=3,
            help='Send reminders for attestations due within this many days (default: 3)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Print what would be sent without actually sending emails'
        )

    def handle(self, *args, **options):
        days_threshold = options['days']
        dry_run = options['dry_run']
        
        today = date.today()
        reminder_date = today + timedelta(days=days_threshold)
        
        self.stdout.write(self.style.SUCCESS(f'\n=== Attestation Reminder System ==='))
        self.stdout.write(f'Date: {today}')
        self.stdout.write(f'Reminder threshold: {days_threshold} days')
        self.stdout.write(f'Dry run: {dry_run}\n')
        
        # Get pending attestations
        pending_attestations = Attestation.objects.filter(
            status='pending'
        ).select_related('policy', 'staff_member')
        
        reminders_sent = 0
        overdue_sent = 0
        
        for attestation in pending_attestations:
            # Check if overdue
            if attestation.is_overdue:
                self.stdout.write(
                    self.style.ERROR(
                        f'OVERDUE: {attestation.staff_member.name} - {attestation.policy.policy_name} '
                        f'(Due: {attestation.due_date}, {abs(attestation.days_until_due)} days overdue)'
                    )
                )
                if not dry_run:
                    if send_attestation_overdue_email(attestation):
                        attestation.reminders_sent += 1
                        attestation.save()
                        overdue_sent += 1
                        self.stdout.write(self.style.SUCCESS('  ✓ Overdue email sent'))
                    else:
                        self.stdout.write(self.style.ERROR('  ✗ Failed to send overdue email'))
                else:
                    self.stdout.write(self.style.WARNING('  (Would send overdue email)'))
                    
            # Check if due soon (within threshold)
            elif attestation.due_date <= reminder_date:
                self.stdout.write(
                    self.style.WARNING(
                        f'DUE SOON: {attestation.staff_member.name} - {attestation.policy.policy_name} '
                        f'(Due: {attestation.due_date}, {attestation.days_until_due} days remaining)'
                    )
                )
                if not dry_run:
                    if send_attestation_reminder_email(attestation):
                        attestation.reminders_sent += 1
                        attestation.save()
                        reminders_sent += 1
                        self.stdout.write(self.style.SUCCESS('  ✓ Reminder email sent'))
                    else:
                        self.stdout.write(self.style.ERROR('  ✗ Failed to send reminder email'))
                else:
                    self.stdout.write(self.style.WARNING('  (Would send reminder email)'))
        
        # Summary
        self.stdout.write(f'\n=== Summary ===')
        self.stdout.write(f'Total pending attestations: {pending_attestations.count()}')
        self.stdout.write(self.style.SUCCESS(f'Reminder emails sent: {reminders_sent}'))
        self.stdout.write(self.style.ERROR(f'Overdue emails sent: {overdue_sent}'))
        
        if dry_run:
            self.stdout.write(self.style.WARNING('\nDry run mode - no emails were actually sent'))
        
        self.stdout.write(self.style.SUCCESS('\n✓ Reminder process completed\n'))
