from django.shortcuts import render, get_object_or_404
from .forms import ComplaintForm
from .models import Complaint

def complaint_list(request):
    return render(request, 'complaints/complaint_list.html')

def submit_complaint(request):
    form = ComplaintForm()
    return render(request, 'complaints/submit_complaint.html', {'form': form})

def complaint_detail(request, pk):
    return render(request, 'complaints/complaint_detail.html', {'pk': pk})
