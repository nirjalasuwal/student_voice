from django import forms
from .models import Complaint

class ComplaintForm(forms.ModelForm):
    image = forms.ImageField(
        required=False,
        label="Upload Image File",
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Complaint
        fields = ['title', 'description', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter complaint title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe your complaint in detail...'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
        }
