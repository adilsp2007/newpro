import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control


# Create your views here.


# ADMIN LOGIN (SEPARATE) 
@never_cache
def admin_login(request):

    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is None or not user.is_staff:
            messages.error(request, "Invalid admin credentials")
            return redirect('admin_login')

        login(request, user)
        return redirect('admin_dashboard')

    return render(request, 'admin_login.html')


# ADMIN DASHBOARD 
@never_cache
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('home')

    search = request.GET.get('search')
    if search:
        users = User.objects.filter(username__icontains=search)
    else:
        users = User.objects.all()

    return render(request, 'admin_dashboard.html', {'users': users})


#  ADMIN CREATE USER 
@never_cache
@login_required
def admin_create_user(request):

    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not username or not email or not password:
            messages.error(request, "All fields are required")
            return redirect('admin_create')

        if not re.match(r'^[a-zA-Z]+$', username):
            messages.error(request, "Username can only contain letters")
            return redirect('admin_create')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('admin_create')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('admin_create')

        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters")
            return redirect('admin_create')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "User created successfully")
        return redirect('admin_dashboard')

    return render(request, 'admin_create.html')


#  ADMIN UPDATE USER 
@never_cache
@login_required
def admin_update_user(request, user_id):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('home')

    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not username or not email:
            messages.error(request, "Username and email are required")
            return redirect('admin_update', user_id=user.id)

        if not re.match(r'^[a-zA-Z]+$', username):
            messages.error(request, "Username can only contain letters")
            return redirect('admin_update', user_id=user.id)
    
        if User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, "Username already exists")
            return redirect('admin_update', user_id=user.id)

        if User.objects.filter(email=email).exclude(id=user.id).exists():
            messages.error(request, "Email already exists")
            return redirect('admin_update', user_id=user.id)

        user.username = username
        user.email = email
        user.is_staff = 'is_staff' in request.POST
        user.is_superuser = 'is_superuser' in request.POST

        if password:
            if len(password) < 8:
                messages.error(request, "Password must be at least 8 characters")
                return redirect('admin_update', user_id=user.id)
            user.set_password(password)

        user.save()
        messages.success(request, "User updated successfully")
        return redirect('admin_dashboard')

    return render(request, 'admin_update.html', {'user': user})


#  ADMIN DELETE USER #
@never_cache
@login_required
def admin_delete_user(request, user_id):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('home')

    user = User.objects.filter(id=user_id).first()
    if not user:
        messages.warning(request, "User already deleted")
        return redirect('admin_dashboard')

    if request.method == 'POST':
        user.delete()
        messages.success(request, "User deleted successfully")
        return redirect('admin_dashboard')

    return render(request, 'admin_delete.html', {'user': user})

