from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from users.models import Student
from departments.models import Category, Department
from complaints.models import Complaint
from complaints.forms import ComplaintForm
import datetime

User = get_user_model()

class StudentModuleTests(TestCase):
    def setUp(self):
        # Create standard Django user accounts
        self.user1 = User.objects.create_user(username='alice', password='password123')
        self.user2 = User.objects.create_user(username='bob', password='password123')
        
        # Create Student profiles linked via UUID
        self.student1 = Student.objects.create(user=self.user1, college_email='alice@college.edu', full_name='Alice Student')
        self.student2 = Student.objects.create(user=self.user2, college_email='bob@college.edu', full_name='Bob Student')
        
        # Create relational locations/departments
        self.d_cse = Department.objects.create(name='Computer Engineering Block', building='Building B')
        self.d_library = Department.objects.create(name='Library', building='Library Building')
        
        # Create relational categories
        self.c_academic = Category.objects.create(name='Academic Department', department=self.d_cse)
        self.c_infra = Category.objects.create(name='Maintenance / Facilities', department=self.d_cse)
        
        # Setup client
        self.client = Client()
        
    def test_complaint_id_autogen(self):
        # Verify that complaint_id (tracking_id) is generated in the correct format
        complaint = Complaint.objects.create(
            student=self.student1,
            category=self.c_academic,
            department=self.d_library,
            title='Broken Chair in Study Hall',
            description='There is a broken chair in the library main reading hall.'
        )
        current_year = datetime.datetime.now().year
        expected_prefix = f"CMP-{current_year}-"
        
        # CMP-YYYY-XXXX -> prefix is 9 characters + 4 digits = 13 characters
        self.assertTrue(complaint.tracking_id.startswith(expected_prefix))
        self.assertEqual(len(complaint.tracking_id), 13)
        self.assertEqual(complaint.complaint_id, complaint.tracking_id) # property check
        
        # Verify sequential number incrementing for the current year
        complaint2 = Complaint.objects.create(
            student=self.student1,
            category=self.c_infra,
            department=self.d_cse,
            title='Leaky tap in Cafeteria washroom',
            description='The tap in the cafeteria washroom is leaking water constantly.'
        )
        
        seq1 = int(complaint.tracking_id.split('-')[-1])
        seq2 = int(complaint2.tracking_id.split('-')[-1])
        self.assertEqual(seq2, seq1 + 1)
        
    def test_form_validation(self):
        # Valid form data (hybrid model captures location text and routes category)
        data = {
            'category': self.c_academic.id,
            'location': 'Library',
            'title': 'Test Title',
            'description': 'Test Description'
        }
        form = ComplaintForm(data=data)
        self.assertTrue(form.is_valid())
        
        # Invalid data: too long description (> 1000 characters)
        data_long = data.copy()
        data_long['description'] = 'x' * 1001
        form_long = ComplaintForm(data=data_long)
        self.assertFalse(form_long.is_valid())
        
        # File validations: Only support .jpg, .jpeg, .png
        bad_file = SimpleUploadedFile("test.txt", b"dummy content file", content_type="text/plain")
        form_bad_file = ComplaintForm(data=data, files={'image': bad_file})
        self.assertFalse(form_bad_file.is_valid())
        self.assertIn('image', form_bad_file.errors)
        
        # File validations: Max size 5 MB (6MB file should be rejected)
        large_file = SimpleUploadedFile("test.png", b"0" * (6 * 1024 * 1024), content_type="image/png")
        form_large_file = ComplaintForm(data=data, files={'image': large_file})
        self.assertFalse(form_large_file.is_valid())
        self.assertIn('image', form_large_file.errors)
 
    def test_dashboard_auth_enforced(self):
        # Dashboard should redirect to login if unauthenticated
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        
    def test_dashboard_statistics(self):
        self.client.login(username='alice', password='password123')
        
        # Seed Alice's complaints with lowercase status
        Complaint.objects.create(student=self.student1, category=self.c_academic, department=self.d_library, title='Pending Task', status='pending')
        Complaint.objects.create(student=self.student1, category=self.c_infra, department=self.d_cse, title='In Progress Task', status='in_progress')
        Complaint.objects.create(student=self.student1, category=self.c_infra, department=self.d_cse, title='Resolved Task', status='resolved')
        
        # Seed Bob's complaints (should not impact Alice's metrics)
        Complaint.objects.create(student=self.student2, category=self.c_academic, department=self.d_library, title='Bobs issue', status='pending')
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        
        stats = response.context['stats']
        self.assertEqual(stats['total'], 3)
        self.assertEqual(stats['pending'], 1)
        self.assertEqual(stats['in_progress'], 1)
        self.assertEqual(stats['resolved'], 1)
        
    def test_search_and_filtering(self):
        self.client.login(username='alice', password='password123')
        
        c1 = Complaint.objects.create(student=self.student1, category=self.c_academic, department=self.d_library, title='Ceiling fan noise', status='pending')
        c2 = Complaint.objects.create(student=self.student1, category=self.c_infra, department=self.d_cse, title='Broken desk lamp', status='in_progress')
        
        # Test query keyword filtering
        response = self.client.get(reverse('dashboard') + '?search=fan')
        self.assertEqual(response.status_code, 200)
        self.assertIn(c1, response.context['recent_complaints'])
        self.assertNotIn(c2, response.context['recent_complaints'])
        
        # Test status dropdown filtering
        response = self.client.get(reverse('dashboard') + '?status=in_progress')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(c1, response.context['recent_complaints'])
        self.assertIn(c2, response.context['recent_complaints'])
        
    def test_complaint_ownership_security(self):
        # Test that Alice cannot access details of Bob's complaints (returns 404)
        self.client.login(username='alice', password='password123')
        
        bob_complaint = Complaint.objects.create(
            student=self.student2,
            category=self.c_academic,
            department=self.d_library,
            title='Bobs secret issue',
            description='This should not be viewable by alice.'
        )
        
        response = self.client.get(reverse('complaint_detail', args=[bob_complaint.tracking_id]))
        self.assertEqual(response.status_code, 404)
 
    def test_complaint_auto_routing(self):
        # Authenticate Alice
        self.client.login(username='alice', password='password123')
        
        # Post a complaint using the Academic category (which maps to Academic Administration department)
        post_data = {
            'category': self.c_academic.id,
            'location': 'Computer Engineering Block',
            'title': 'Registration Issue',
            'description': 'Cannot register for CSE elective course.'
        }
        response = self.client.post(reverse('submit_complaint'), data=post_data)
        self.assertEqual(response.status_code, 302) # Redirect to dashboard
        
        # Verify the created complaint's department was automatically resolved and location saved
        complaint = Complaint.objects.get(title='Registration Issue')
        self.assertEqual(complaint.department.name, 'Academic Administration')
        self.assertEqual(complaint.location, 'Computer Engineering Block')
