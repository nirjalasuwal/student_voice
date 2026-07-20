from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from .forms import StudentLoginForm
from .models import Student, User
from complaints.models import Complaint
from notifications.models import Notification

def get_student_profile(user):
    """
    Helper function to safely resolve or provision a Student profile linked 
    to the logged-in User account.
    """
    profile, created = Student.objects.get_or_create(
        user=user,
        defaults={
            'college_email': user.email if user.email else f"{user.username}@college.edu",
            'full_name': user.get_full_name() if user.get_full_name() else user.username.capitalize()
        }
    )
    return profile


def home(request):
    return render(request, 'users/home.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = StudentLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['college_email']
            password = form.cleaned_data['password']
            
            try:
                student = Student.objects.get(college_email=email)
                username = student.user.username
            except Student.DoesNotExist:
                user_obj = User.objects.filter(email=email).first()
                if user_obj:
                    username = user_obj.username
                else:
                    username = email

            user = authenticate(request, username=username, password=password)
            if user is not None:
                auth_login(request, user)
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                form.add_error(None, "Invalid email or password.")
    else:
        form = StudentLoginForm()
        
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    auth_logout(request)
    return render(request, 'users/logout.html')


@login_required
def dashboard(request):
    profile = get_student_profile(request.user)
    student_complaints = Complaint.objects.filter(student=profile)
    
    stats = {
        'total': student_complaints.count(),
        'pending': student_complaints.filter(status='pending').count(),
        'in_progress': student_complaints.filter(status='in_progress').count(),
        'resolved': student_complaints.filter(status='resolved').count(),
        'rejected': student_complaints.filter(status='rejected').count(),
    }
    
    notifications = Notification.objects.filter(student=profile, is_read=False).order_by('-created_at')
    
    filtered_complaints = student_complaints
    
    search_query = request.GET.get('search', '').strip()
    if search_query:
        filtered_complaints = filtered_complaints.filter(title__icontains=search_query)
        
    status_filter = request.GET.get('status', '').strip().lower()
    if status_filter and status_filter != 'all':
        filtered_complaints = filtered_complaints.filter(status=status_filter)
        
    sort_by = request.GET.get('sort', 'newest').strip()
    if sort_by == 'oldest':
        filtered_complaints = filtered_complaints.order_by('created_at')
    else:
        filtered_complaints = filtered_complaints.order_by('-created_at')
        
    recent_complaints = filtered_complaints[:5]
    original_status_filter = request.GET.get('status', 'All')
    
    context = {
        'stats': stats,
        'notifications': notifications,
        'recent_complaints': recent_complaints,
        'search_query': search_query,
        'status_filter': original_status_filter,
        'sort_by': sort_by,
        'total_filtered': filtered_complaints.count(),
    }
    return render(request, 'complaints/dashboard.html', context)
