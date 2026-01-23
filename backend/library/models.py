from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator


class User(AbstractUser):
    """Custom User model extending AbstractUser"""
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('librarian', 'Librarian'),
        ('member', 'Member'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


class Book(models.Model):
    """Book model"""
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=13, unique=True)
    publisher = models.CharField(max_length=100, blank=True, null=True)
    publication_date = models.DateField(blank=True, null=True)
    category = models.CharField(max_length=50, blank=True, null=True)
    total_copies = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    available_copies = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    description = models.TextField(blank=True, null=True)
    # cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True)  # Requires Pillow
    cover_image = models.CharField(max_length=500, blank=True, null=True)  # URL to image for now
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} by {self.author}"

    def save(self, *args, **kwargs):
        if not self.pk:
            self.available_copies = self.total_copies
        super().save(*args, **kwargs)


class Member(models.Model):
    """Member model - represents library members"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='member_profile')
    member_id = models.CharField(max_length=20, unique=True)
    date_joined = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    max_books_allowed = models.IntegerField(default=5, validators=[MinValueValidator(1)])
    
    def __str__(self):
        return f"{self.user.username} ({self.member_id})"

    def get_current_issued_books_count(self):
        """Get count of currently issued books"""
        return self.issue_records.filter(returned=False).count()

    def can_issue_book(self):
        """Check if member can issue more books"""
        return self.is_active and self.get_current_issued_books_count() < self.max_books_allowed


class IssueRecord(models.Model):
    """Record of book issues and returns"""
    STATUS_CHOICES = [
        ('issued', 'Issued'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
    ]
    
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='issue_records')
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='issue_records')
    issued_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='issued_books')
    issue_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateTimeField(null=True, blank=True)
    returned = models.BooleanField(default=False)
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='issued')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-issue_date']

    def __str__(self):
        return f"{self.book.title} - {self.member.user.username} ({self.status})"

    def calculate_fine(self):
        """Calculate fine if book is overdue"""
        if not self.returned and self.due_date:
            from django.utils import timezone
            today = timezone.now().date()
            if today > self.due_date:
                days_overdue = (today - self.due_date).days
                # Fine: $1 per day overdue
                self.fine_amount = days_overdue * 1.00
                self.status = 'overdue'
                self.save()
                return self.fine_amount
        return 0.00
