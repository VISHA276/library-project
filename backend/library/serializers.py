from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Book, Member, IssueRecord
from datetime import datetime, timedelta


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'address', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    password2 = serializers.CharField(write_only=True, required=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name', 'phone', 'address']

    def validate_password(self, value):
        """Validate password with custom rules"""
        if not value:
            raise serializers.ValidationError("Password is required.")
        if len(value) < 6:
            raise serializers.ValidationError("Password must be at least 6 characters long.")
        # Optional: Add more validation if needed
        # validate_password(value)  # Uncomment for strict Django validation
        return value

    def validate_password2(self, value):
        """Validate password confirmation"""
        if not value:
            raise serializers.ValidationError("Password confirmation is required.")
        if len(value) < 6:
            raise serializers.ValidationError("Password confirmation must be at least 6 characters long.")
        return value

    def validate(self, attrs):
        password = attrs.get('password')
        password2 = attrs.get('password2')
        
        if password and password2 and password != password2:
            raise serializers.ValidationError({
                "password": "Passwords do not match.",
                "password2": "Passwords do not match."
            })
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        # Create member profile if role is member
        if user.role == 'member':
            Member.objects.create(
                user=user,
                member_id=f"MEM{user.id:05d}"
            )
        return user


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class BookListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for book listing"""
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'isbn', 'category', 'available_copies', 'total_copies', 'cover_image']


class MemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    current_issued_count = serializers.SerializerMethodField()

    class Meta:
        model = Member
        fields = ['id', 'user', 'member_id', 'date_joined', 'is_active', 'max_books_allowed', 'current_issued_count']
        read_only_fields = ['id', 'member_id', 'date_joined']

    def get_current_issued_count(self, obj):
        return obj.get_current_issued_books_count()


class IssueRecordSerializer(serializers.ModelSerializer):
    book = BookListSerializer(read_only=True)
    member = MemberSerializer(read_only=True)
    issued_by_name = serializers.CharField(source='issued_by.username', read_only=True)

    class Meta:
        model = IssueRecord
        fields = '__all__'
        read_only_fields = ['issue_date', 'created_at', 'updated_at', 'issued_by']


class IssueBookSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    member_id = serializers.IntegerField()
    due_date = serializers.DateField(required=False)

    def validate(self, attrs):
        book_id = attrs['book_id']
        member_id = attrs['member_id']

        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            raise serializers.ValidationError({"book_id": "Book not found."})

        try:
            member = Member.objects.get(id=member_id)
        except Member.DoesNotExist:
            raise serializers.ValidationError({"member_id": "Member not found."})

        if book.available_copies <= 0:
            raise serializers.ValidationError({"book_id": "No copies available."})

        if not member.can_issue_book():
            raise serializers.ValidationError({"member_id": "Member has reached maximum book limit or is inactive."})

        attrs['book'] = book
        attrs['member'] = member
        return attrs


class ReturnBookSerializer(serializers.Serializer):
    issue_record_id = serializers.IntegerField()

    def validate(self, attrs):
        issue_record_id = attrs['issue_record_id']
        try:
            issue_record = IssueRecord.objects.get(id=issue_record_id)
        except IssueRecord.DoesNotExist:
            raise serializers.ValidationError({"issue_record_id": "Issue record not found."})

        if issue_record.returned:
            raise serializers.ValidationError({"issue_record_id": "Book already returned."})

        attrs['issue_record'] = issue_record
        return attrs
