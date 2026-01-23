from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Book, Member, IssueRecord


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_staff']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address')}),
    )


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'isbn', 'total_copies', 'available_copies', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['title', 'author', 'isbn']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['member_id', 'user', 'date_joined', 'is_active', 'max_books_allowed']
    list_filter = ['is_active', 'date_joined']
    search_fields = ['member_id', 'user__username', 'user__email']
    readonly_fields = ['date_joined']


@admin.register(IssueRecord)
class IssueRecordAdmin(admin.ModelAdmin):
    list_display = ['book', 'member', 'issue_date', 'due_date', 'returned', 'status', 'fine_amount']
    list_filter = ['status', 'returned', 'issue_date']
    search_fields = ['book__title', 'member__user__username', 'member__member_id']
    readonly_fields = ['issue_date', 'created_at', 'updated_at']
