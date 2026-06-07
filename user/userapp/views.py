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



#  USER SIGNUP 
@never_cache
def signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        context = {
            'username': username,
            'email': email,
        }

        if not username or not email or not password or not confirm_password:
            messages.error(request, "All fields are required")
            return render(request, 'signup.html', context)

        if not re.match(r'^[a-zA-Z]+$', username):
            messages.error(request, "Name/Username can only contain letters")
            return render(request, 'signup.html', context)

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, 'signup.html', context)

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return render(request, 'signup.html', context)

        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters")
            return render(request, 'signup.html', context)

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, 'signup.html', context)

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully")
        return redirect('login')

    return render(request, 'signup.html')

#  USSER LOGIN
@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')  

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, "All fields are required")
            return redirect('login')

        user = authenticate(request, username=username, password=password)
        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect('login')

        login(request, user)
        return redirect('home')

    return render(request, 'login.html')

#  USER HOME 
@never_cache
@login_required
def home_view(request):
    return render(request, 'home.html')


#  USER LOGOUT 
def logout_view(request):
    logout(request)  # session destroyed
    return redirect('login')

