from django.db import models
import uuid


class Department(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    name = models.CharField(max_length=100)
    building = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
   

    class Meta:
        db_table = "departments"

    def __str__(self):
        return self.name


class Category(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    name = models.CharField(max_length=100)
    department = models.ForeignKey(
        Department,
        on_delete=models.RESTRICT,
        db_column="department_id"
    )

    class Meta:
        db_table = "categories"

    def __str__(self):
        return f"{self.name} ({self.department.name})"