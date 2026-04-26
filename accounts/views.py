from django.shortcuts import render, redirect
from core.models import User
from django.contrib.auth import authenticate, login, logout


from core.models import User
from django.shortcuts import render, redirect
def home(request):
    return render(request, 'home.html')
def register_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'User exists'})

        User.objects.create_user(username=username, password=password)
        return redirect('login')   # or home

    return render(request, 'register.html')


def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # 👇 IMPORTANT LOGIC
            if user.is_admin:
                return redirect('admin_dashboard')   # admin
            else:
                return redirect('dashboard')    # normal user

        else:
            return render(request, 'login.html', {'error': 'Invalid login'})

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')
