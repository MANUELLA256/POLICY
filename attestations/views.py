from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from datetime import date, timedelta
from .models import Attestation, AttestationCertificate, StaffMember
from .forms import AttestationForm, BulkAttestationForm, StaffMemberForm, AttestationCompletionForm
from policies.models import Policy
from .notifications import (
    send_attestation_assignment_email,
    send_attestation_completion_confirmation,
    send_bulk_assignment_summary
)


@login_required
def attestation_list(request):
    """Attestations overview and management"""
    
    attestations = Attestation.objects.select_related('policy', 'staff_member').all()
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        attestations = attestations.filter(
            Q(policy__title__icontains=search_query) | 
            Q(staff_member__name__icontains=search_query)
        )
    
    # Status filter
    status_filter = request.GET.get('status', '')
    if status_filter:
        attestations = attestations.filter(status=status_filter)
    
    # Stats
    total_attestations = Attestation.objects.count()
    completed_attestations = Attestation.objects.filter(status='completed').count()
    pending_attestations = Attestation.objects.filter(status='pending').count()
    overdue_attestations = Attestation.objects.filter(status='overdue').count()
    completion_rate = round((completed_attestations / total_attestations * 100)) if total_attestations > 0 else 0
    
    # Certificates
    certificates = AttestationCertificate.objects.select_related(
        'attestation__policy', 
        'attestation__staff_member'
    ).all()
    
    # Staff overview
    staff_members = StaffMember.objects.all()
    staff_stats = []
    for staff in staff_members:
        staff_attestations = Attestation.objects.filter(staff_member=staff)
        total = staff_attestations.count()
        completed = staff_attestations.filter(status='completed').count()
        pending = staff_attestations.filter(status='pending').count()
        overdue = staff_attestations.filter(status='overdue').count()
        rate = round((completed / total * 100)) if total > 0 else 0
        
        staff_stats.append({
            'staff': staff,
            'total': total,
            'completed': completed,
            'pending': pending,
            'overdue': overdue,
            'rate': rate,
        })
    
    # Analytics - by policy
    policies = Policy.objects.filter(status='active')
    policy_stats = []
    for policy in policies:
        policy_attestations = Attestation.objects.filter(policy=policy)
        total = policy_attestations.count()
        completed = policy_attestations.filter(status='completed').count()
        rate = round((completed / total * 100)) if total > 0 else 0
        
        policy_stats.append({
            'policy': policy,
            'total': total,
            'completed': completed,
            'rate': rate,
        })
    
    context = {
        'attestations': attestations,
        'certificates': certificates,
        'staff_stats': staff_stats,
        'policy_stats': policy_stats,
        'total_attestations': total_attestations,
        'completed_attestations': completed_attestations,
        'pending_attestations': pending_attestations,
        'overdue_attestations': overdue_attestations,
        'completion_rate': completion_rate,
        'search_query': search_query,
        'status_filter': status_filter,
        'current_page': 'attestations',
    }
    
    return render(request, 'attestations.html', context)


@login_required
def attestation_create(request):
    """Create a single attestation"""
    if request.method == 'POST':
        form = AttestationForm(request.POST)
        if form.is_valid():
            attestation = form.save()
            
            # Send email notification to staff member
            email_sent = send_attestation_assignment_email(attestation)
            
            if email_sent:
                messages.success(request, f'Attestation assigned to {attestation.staff_member.name} and email notification sent')
            else:
                messages.success(request, f'Attestation assigned to {attestation.staff_member.name} (email notification failed)')
            
            return redirect('attestations:attestation_list')
        else:
            # Show validation errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = AttestationForm()
    
    context = {
        'form': form,
        'action': 'Create',
        'current_page': 'attestations',
    }
    return render(request, 'attestation_form.html', context)


@login_required
def attestation_bulk_assign(request):
    """Assign a policy to multiple staff members at once"""
    if request.method == 'POST':
        form = BulkAttestationForm(request.POST)
        if form.is_valid():
            policy = form.cleaned_data['policy']
            staff_members = form.cleaned_data['staff_members']
            assigned_date = form.cleaned_data['assigned_date']
            due_date = form.cleaned_data['due_date']
            
            created_count = 0
            for staff in staff_members:
                # Check if attestation already exists
                if not Attestation.objects.filter(policy=policy, staff_member=staff).exists():
                    attestation = Attestation.objects.create(
                        policy=policy,
                        staff_member=staff,
                        assigned_date=assigned_date,
                        due_date=due_date,
                        status='pending'
                    )
                    # Send email notification to each staff member
                    send_attestation_assignment_email(attestation)
                    created_count += 1
            
            # Send summary email to admin
            if created_count > 0 and request.user.email:
                send_bulk_assignment_summary(created_count, policy.policy_name, request.user.email)
            
            messages.success(request, f'Policy assigned to {created_count} staff member(s) with email notifications sent')
            return redirect('attestations:attestation_list')
    else:
        form = BulkAttestationForm(request.GET or None)
        # Filter staff by department if requested
        department = request.GET.get('department', '')
        if department:
            form.fields['staff_members'].queryset = StaffMember.objects.filter(department=department)
    
    context = {
        'form': form,
        'current_page': 'attestations',
    }
    return render(request, 'attestation_bulk_assign.html', context)


@login_required
def attestation_complete(request, attestation_id):
    """Mark an attestation as completed"""
    attestation = get_object_or_404(Attestation, id=attestation_id)
    
    if request.method == 'POST':
        form = AttestationCompletionForm(request.POST)
        if form.is_valid():
            attestation.status = 'completed'
            attestation.completed_date = date.today()
            attestation.save()
            
            # Update policy acknowledgment count
            policy = attestation.policy
            policy.acknowledged_by += 1
            policy.save()
            
            # Send confirmation email
            email_sent = send_attestation_completion_confirmation(attestation)
            
            if email_sent:
                messages.success(request, f'You have successfully attested to "{attestation.policy.policy_name}". A confirmation email has been sent.')
            else:
                messages.success(request, f'You have successfully attested to "{attestation.policy.policy_name}"')
            
            return redirect('attestations:attestation_list')
    else:
        form = AttestationCompletionForm()
    
    context = {
        'attestation': attestation,
        'form': form,
        'current_page': 'attestations',
    }
    return render(request, 'attestation_complete.html', context)


@login_required
def attestation_edit(request, attestation_id):
    """Edit an existing attestation"""
    attestation = get_object_or_404(Attestation, id=attestation_id)
    
    if request.method == 'POST':
        form = AttestationForm(request.POST, instance=attestation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Attestation updated successfully')
            return redirect('attestations:attestation_list')
    else:
        form = AttestationForm(instance=attestation)
    
    context = {
        'form': form,
        'attestation': attestation,
        'action': 'Edit',
        'current_page': 'attestations',
    }
    return render(request, 'attestation_form.html', context)


@login_required
def attestation_delete(request, attestation_id):
    """Delete an attestation"""
    attestation = get_object_or_404(Attestation, id=attestation_id)
    
    if request.method == 'POST':
        staff_name = attestation.staff_member.name
        policy_name = attestation.policy.policy_name
        attestation.delete()
        messages.success(request, f'Attestation for {staff_name} - {policy_name} deleted')
        return redirect('attestations:attestation_list')
    
    context = {
        'attestation': attestation,
        'current_page': 'attestations',
    }
    return render(request, 'attestation_confirm_delete.html', context)


@login_required
def staff_member_list(request):
    """List all staff members"""
    staff_members = StaffMember.objects.all()
    
    # Department filter
    department_filter = request.GET.get('department', '')
    if department_filter:
        staff_members = staff_members.filter(department=department_filter)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        staff_members = staff_members.filter(
            Q(name__icontains=search_query) | 
            Q(email__icontains=search_query) |
            Q(role__icontains=search_query)
        )
    
    context = {
        'staff_members': staff_members,
        'departments': StaffMember.DEPARTMENT_CHOICES,
        'department_filter': department_filter,
        'search_query': search_query,
        'current_page': 'attestations',
    }
    return render(request, 'staff_member_list.html', context)


@login_required
def staff_member_create(request):
    """Create a new staff member"""
    if request.method == 'POST':
        form = StaffMemberForm(request.POST)
        if form.is_valid():
            staff = form.save()
            messages.success(request, f'Staff member "{staff.name}" created successfully')
            return redirect('attestations:staff_member_list')
    else:
        form = StaffMemberForm()
    
    context = {
        'form': form,
        'action': 'Create',
        'current_page': 'attestations',
    }
    return render(request, 'staff_member_form.html', context)


@login_required
def staff_member_edit(request, staff_id):
    """Edit a staff member"""
    staff = get_object_or_404(StaffMember, id=staff_id)
    
    if request.method == 'POST':
        form = StaffMemberForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, f'Staff member "{staff.name}" updated successfully')
            return redirect('attestations:staff_member_list')
    else:
        form = StaffMemberForm(instance=staff)
    
    context = {
        'form': form,
        'staff': staff,
        'action': 'Edit',
        'current_page': 'attestations',
    }
    return render(request, 'staff_member_form.html', context)


@login_required
def staff_member_delete(request, staff_id):
    """Delete a staff member"""
    staff = get_object_or_404(StaffMember, id=staff_id)
    
    if request.method == 'POST':
        name = staff.name
        staff.delete()
        messages.success(request, f'Staff member "{name}" deleted successfully')
        return redirect('attestations:staff_member_list')
    
    context = {
        'staff': staff,
        'current_page': 'attestations',
    }
    return render(request, 'staff_member_confirm_delete.html', context)


@login_required
def staff_member_detail(request, staff_id):
    """View staff member details and their attestations"""
    staff = get_object_or_404(StaffMember, id=staff_id)
    attestations = Attestation.objects.filter(staff_member=staff).select_related('policy')
    
    # Stats
    total = attestations.count()
    completed = attestations.filter(status='completed').count()
    pending = attestations.filter(status='pending').count()
    overdue = attestations.filter(status='overdue').count()
    completion_rate = round((completed / total * 100)) if total > 0 else 0
    
    context = {
        'staff': staff,
        'attestations': attestations,
        'total': total,
        'completed': completed,
        'pending': pending,
        'overdue': overdue,
        'completion_rate': completion_rate,
        'current_page': 'attestations',
    }
    return render(request, 'staff_member_detail.html', context)
