from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.db import IntegrityError


def login_view(request):
    """Handle user login"""
    # If user is already authenticated, redirect to dashboard
    if request.user.is_authenticated:
        return redirect('policies:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            
            # Redirect to next page if specified, otherwise dashboard
            next_url = request.GET.get('next', 'policies:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    
    return render(request, 'authentication/login.html')


def register_view(request):
    """Handle user registration"""
    # If user is already authenticated, redirect to dashboard
    if request.user.is_authenticated:
        return redirect('policies:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        # Validation
        if not all([username, email, password, password_confirm]):
            messages.error(request, 'All fields are required.')
            return render(request, 'authentication/register.html')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'authentication/register.html')
        
        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'authentication/register.html')
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('authentication:login')
            
        except IntegrityError:
            messages.error(request, 'Username or email already exists.')
        except Exception as e:
            messages.error(request, f'An error occurred: {str(e)}')
    
    return render(request, 'authentication/register.html')


def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.info(request, 'You have been successfully logged out.')
    return redirect('authentication:login')


@login_required
def profile_view(request):
    """Display user profile"""
    return render(request, 'authentication/profile.html')
