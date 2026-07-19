from django.shortcuts import render
from .forms import StudentLoginForm

def home(request):
    return render(request, 'users/home.html')

def login_view(request):
    form = StudentLoginForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    return render(request, 'users/logout.html')

def dashboard(request):
    return render(request, 'users/dashboard.html')
