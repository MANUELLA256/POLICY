from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from datetime import date, timedelta
from .models import Obligation


def obligation_list(request):
    """Obligations overview and management"""
    
    obligations = Obligation.objects.all()
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        obligations = obligations.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Filters
    status_filter = request.GET.get('status', '')
    if status_filter:
        obligations = obligations.filter(status=status_filter)
    
    category_filter = request.GET.get('category', '')
    if category_filter:
        obligations = obligations.filter(category=category_filter)
    
    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        obligations = obligations.filter(priority=priority_filter)
    
    # Stats
    total_obligations = Obligation.objects.count()
    completed_obligations = Obligation.objects.filter(status='completed').count()
    pending_obligations = Obligation.objects.filter(status='pending').count()
    in_progress_obligations = Obligation.objects.filter(status='in-progress').count()
    overdue_obligations = Obligation.objects.filter(status='overdue').count()
    
    today = date.today()
    thirty_days_from_now = today + timedelta(days=30)
    upcoming_obligations = Obligation.objects.filter(
        due_date__gte=today,
        due_date__lte=thirty_days_from_now
    ).exclude(status='completed')
    
    compliance_rate = round((completed_obligations / total_obligations * 100)) if total_obligations > 0 else 0
    
    # Category stats
    category_stats = []
    for cat_code, cat_name in Obligation.CATEGORY_CHOICES:
        cat_obligations = Obligation.objects.filter(category=cat_code)
        total = cat_obligations.count()
        completed = cat_obligations.filter(status='completed').count()
        rate = round((completed / total * 100)) if total > 0 else 0
        
        category_stats.append({
            'code': cat_code,
            'name': cat_name,
            'total': total,
            'completed': completed,
            'rate': rate,
        })
    
    # Priority stats
    priority_stats = []
    for pri_code, pri_name in Obligation.PRIORITY_CHOICES:
        pri_obligations = Obligation.objects.filter(priority=pri_code)
        total = pri_obligations.count()
        completed = pri_obligations.filter(status='completed').count()
        
        priority_stats.append({
            'code': pri_code,
            'name': pri_name,
            'total': total,
            'completed': completed,
        })
    
    context = {
        'obligations': obligations,
        'upcoming_obligations': upcoming_obligations,
        'total_obligations': total_obligations,
        'completed_obligations': completed_obligations,
        'pending_obligations': pending_obligations,
        'in_progress_obligations': in_progress_obligations,
        'overdue_obligations': overdue_obligations,
        'upcoming_count': upcoming_obligations.count(),
        'compliance_rate': compliance_rate,
        'category_stats': category_stats,
        'priority_stats': priority_stats,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'priority_filter': priority_filter,
        'categories': Obligation.CATEGORY_CHOICES,
        'priorities': Obligation.PRIORITY_CHOICES,
        'statuses': Obligation.STATUS_CHOICES,
        'current_page': 'obligations',
    }
    
    return render(request, 'obligations.html', context)
