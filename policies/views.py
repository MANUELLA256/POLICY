from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from datetime import date, timedelta
from .models import Policy, AuditLog
from .forms import PolicyForm
from attestations.models import Attestation, StaffMember
from obligations.models import Obligation


@login_required
def dashboard(request):
    """Main dashboard view with overview of all modules"""
    
    # Policy Stats
    policies = Policy.objects.all()
    total_policies = policies.count()
    active_policies = policies.filter(status='active').count()
    draft_policies = policies.filter(status='draft').count()
    review_policies = policies.filter(status='review').count()
    archived_policies = policies.filter(status='archived').count()
    
    today = date.today()
    
    # Calculate expired and due for review based on expiry_date
    expired_policies = policies.filter(expiry_date__lt=today).count()
    thirty_days_from_now = today + timedelta(days=30)
    due_for_review = policies.filter(
        expiry_date__gte=today,
        expiry_date__lte=thirty_days_from_now,
        status='active'
    ).count()
    
    # Attestation Stats
    attestations = Attestation.objects.all()
    total_attestations = attestations.count()
    completed_attestations = attestations.filter(status='completed').count()
    pending_attestations = attestations.filter(status='pending').count()
    overdue_attestations = attestations.filter(status='overdue').count()
    attestation_completion_rate = round((completed_attestations / total_attestations * 100)) if total_attestations > 0 else 0
    
    # Obligation Stats
    obligations = Obligation.objects.all()
    total_obligations = obligations.count()
    completed_obligations = obligations.filter(status='completed').count()
    pending_obligations = obligations.filter(status='pending').count()
    in_progress_obligations = obligations.filter(status='in-progress').count()
    overdue_obligations = obligations.filter(status='overdue').count()
    obligation_compliance_rate = round((completed_obligations / total_obligations * 100)) if total_obligations > 0 else 0
    
    thirty_days_from_now = today + timedelta(days=30)
    upcoming_obligations = obligations.filter(
        due_date__gte=today,
        due_date__lte=thirty_days_from_now
    ).exclude(status='completed').count()
    
    total_staff = StaffMember.objects.count()
    
    context = {
        'total_policies': total_policies,
        'active_policies': active_policies,
        'draft_policies': draft_policies,
        'review_policies': review_policies,
        'archived_policies': archived_policies,
        'expired_policies': expired_policies,
        'due_for_review': due_for_review,
        
        'total_attestations': total_attestations,
        'completed_attestations': completed_attestations,
        'pending_attestations': pending_attestations,
        'overdue_attestations': overdue_attestations,
        'attestation_completion_rate': attestation_completion_rate,
        
        'total_obligations': total_obligations,
        'completed_obligations': completed_obligations,
        'pending_obligations': pending_obligations,
        'in_progress_obligations': in_progress_obligations,
        'overdue_obligations': overdue_obligations,
        'upcoming_obligations': upcoming_obligations,
        'obligation_compliance_rate': obligation_compliance_rate,
        
        'total_staff': total_staff,
        'current_page': 'dashboard',
    }
    
    return render(request, 'dashboard.html', context)


@login_required
def policy_list(request):
    """Policy list and management view"""
    
    policies = Policy.objects.all()
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        policies = policies.filter(
            Q(policy_number__icontains=search_query) | 
            Q(policy_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Filters
    status_filter = request.GET.get('status', '')
    if status_filter:
        policies = policies.filter(status=status_filter)
    
    division_filter = request.GET.get('division', '')
    if division_filter:
        policies = policies.filter(division=division_filter)
    
    # Get policy details if selected
    selected_policy_id = request.GET.get('policy_id')
    selected_policy = None
    audit_logs = []
    
    if selected_policy_id:
        selected_policy = get_object_or_404(Policy, id=selected_policy_id)
        audit_logs = selected_policy.audit_logs.all()[:10]
        recent_acknowledgments = selected_policy.get_recent_acknowledgments(10)
    
    context = {
        'policies': policies,
        'selected_policy': selected_policy,
        'audit_logs': audit_logs,
        'recent_acknowledgments': recent_acknowledgments if selected_policy_id else [],
        'search_query': search_query,
        'status_filter': status_filter,
        'division_filter': division_filter,
        'divisions': Policy.DIVISION_CHOICES,
        'statuses': Policy.STATUS_CHOICES,
        'current_page': 'policies',
    }
    
    return render(request, 'policies.html', context)


@login_required
def settings_view(request):
    """Settings page view"""
    context = {
        'current_page': 'settings',
    }
    return render(request, 'settings.html', context)


@login_required
def policy_create(request):
    """Create new policy"""
    if request.method == 'POST':
        form = PolicyForm(request.POST, request.FILES)
        if form.is_valid():
            policy = form.save()
            
            # Create audit log
            AuditLog.objects.create(
                policy=policy,
                action='created',
                user=request.user.username,
                details=f'Policy {policy.policy_number} created'
            )
            
            messages.success(request, f'Policy "{policy.policy_name}" created successfully!')
            return redirect('policies:policy_list')
    else:
        form = PolicyForm()
    
    context = {
        'form': form,
        'action': 'Create',
        'current_page': 'policies',
    }
    return render(request, 'policy_form.html', context)


@login_required
def policy_edit(request, policy_id):
    """Edit existing policy"""
    policy = get_object_or_404(Policy, id=policy_id)
    
    if request.method == 'POST':
        form = PolicyForm(request.POST, request.FILES, instance=policy)
        if form.is_valid():
            updated_policy = form.save()
            
            # Create audit log
            AuditLog.objects.create(
                policy=updated_policy,
                action='updated',
                user=request.user.username,
                details=f'Policy {updated_policy.policy_number} updated'
            )
            
            messages.success(request, f'Policy "{updated_policy.policy_name}" updated successfully!')
            return redirect('policies:policy_list')
    else:
        form = PolicyForm(instance=policy)
    
    context = {
        'form': form,
        'policy': policy,
        'action': 'Edit',
        'current_page': 'policies',
    }
    return render(request, 'policy_form.html', context)


@login_required
def policy_delete(request, policy_id):
    """Delete policy"""
    policy = get_object_or_404(Policy, id=policy_id)
    
    if request.method == 'POST':
        policy_name = policy.policy_name
        policy.delete()
        messages.success(request, f'Policy "{policy_name}" deleted successfully!')
        return redirect('policies:policy_list')
    
    context = {
        'policy': policy,
        'current_page': 'policies',
    }
    return render(request, 'policy_confirm_delete.html', context)
