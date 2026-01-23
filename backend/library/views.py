from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import Book, Member, IssueRecord
from .serializers import (
    UserSerializer, UserRegistrationSerializer, BookSerializer, BookListSerializer,
    MemberSerializer, IssueRecordSerializer, IssueBookSerializer, ReturnBookSerializer
)

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """User registration endpoint"""
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class BookViewSet(viewsets.ModelViewSet):
    """ViewSet for Book operations"""
    queryset = Book.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'list':
            return BookListSerializer
        return BookSerializer

    def get_queryset(self):
        queryset = Book.objects.all()
        search = self.request.query_params.get('search', None)
        category = self.request.query_params.get('category', None)
        author = self.request.query_params.get('author', None)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(author__icontains=search) |
                Q(isbn__icontains=search)
            )
        
        if category:
            queryset = queryset.filter(category__icontains=category)
        
        if author:
            queryset = queryset.filter(author__icontains=author)

        return queryset

    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        """Check book availability"""
        book = self.get_object()
        return Response({
            'available_copies': book.available_copies,
            'total_copies': book.total_copies,
            'is_available': book.available_copies > 0
        })


class MemberViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Member operations"""
    queryset = Member.objects.filter(is_active=True)
    serializer_class = MemberSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Member.objects.filter(is_active=True)
        search = self.request.query_params.get('search', None)
        
        if search:
            queryset = queryset.filter(
                Q(member_id__icontains=search) |
                Q(user__username__icontains=search) |
                Q(user__email__icontains=search)
            )
        
        # Non-admin users can only see their own profile
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        
        return queryset

    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """Get current user's member profile"""
        try:
            member = Member.objects.get(user=request.user)
            serializer = self.get_serializer(member)
            return Response(serializer.data)
        except Member.DoesNotExist:
            return Response(
                {'error': 'Member profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class IssueRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for IssueRecord operations"""
    serializer_class = IssueRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = IssueRecord.objects.all()
        
        # Non-admin users can only see their own records
        if not self.request.user.is_staff:
            try:
                member = Member.objects.get(user=self.request.user)
                queryset = queryset.filter(member=member)
            except Member.DoesNotExist:
                queryset = IssueRecord.objects.none()
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by returned
        returned = self.request.query_params.get('returned', None)
        if returned is not None:
            queryset = queryset.filter(returned=returned.lower() == 'true')
        
        return queryset

    @action(detail=False, methods=['post'])
    def issue(self, request):
        """Issue a book to a member"""
        serializer = IssueBookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        book = serializer.validated_data['book']
        member = serializer.validated_data['member']
        due_date = serializer.validated_data.get('due_date')
        
        # Default due date: 14 days from now
        if not due_date:
            due_date = (timezone.now() + timedelta(days=14)).date()
        
        # Create issue record
        issue_record = IssueRecord.objects.create(
            book=book,
            member=member,
            issued_by=request.user,
            due_date=due_date
        )
        
        # Update book availability
        book.available_copies -= 1
        book.save()
        
        return Response(
            IssueRecordSerializer(issue_record).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'])
    def return_book(self, request):
        """Return a book"""
        serializer = ReturnBookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        issue_record = serializer.validated_data['issue_record']
        
        # Calculate fine if overdue
        issue_record.calculate_fine()
        
        # Update issue record
        issue_record.returned = True
        issue_record.return_date = timezone.now()
        issue_record.status = 'returned'
        issue_record.save()
        
        # Update book availability
        issue_record.book.available_copies += 1
        issue_record.book.save()
        
        return Response(
            IssueRecordSerializer(issue_record).data,
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'])
    def my_books(self, request):
        """Get current user's issued books"""
        try:
            member = Member.objects.get(user=request.user)
            records = IssueRecord.objects.filter(member=member, returned=False)
            serializer = self.get_serializer(records, many=True)
            return Response(serializer.data)
        except Member.DoesNotExist:
            return Response(
                {'error': 'Member profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
