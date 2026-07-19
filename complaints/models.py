from django.db import models
import uuid


class Complaint(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved"),
        ("rejected", "Rejected"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    student = models.ForeignKey(
        "users.Student",
        on_delete=models.CASCADE,
        db_column="student_id"
    )
    category = models.ForeignKey(
        "departments.Category",
        on_delete=models.RESTRICT,
        db_column="category_id"
    )
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.RESTRICT,
        db_column="department_id"
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    image_url = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="medium"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "complaints"

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"


class StatusHistory(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        db_column="complaint_id"
    )
    status = models.CharField(
        max_length=20,
        choices=Complaint.STATUS_CHOICES
    )
    remarks = models.TextField(null=True, blank=True)
    updated_by = models.ForeignKey(
        "users.Staff",
        on_delete=models.RESTRICT,
        db_column="updated_by"
    )
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "status_history"

    def __str__(self):
        return f"History: {self.complaint.title} -> {self.get_status_display()}"


class IdentityRevealLog(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        db_column="complaint_id"
    )
    revealed_by = models.ForeignKey(
        "users.Staff",
        on_delete=models.RESTRICT,
        db_column="revealed_by"
    )
    reason = models.TextField()
    revealed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "identity_reveal_logs"

    def __str__(self):
        return f"Reveal: {self.complaint.title} by {self.revealed_by.name}"
