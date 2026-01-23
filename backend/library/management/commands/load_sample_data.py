from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from library.models import Book, Member, IssueRecord
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Load sample data for the library management system'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@library.com',
                'first_name': 'Library',
                'last_name': 'Administrator',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('[OK] Created admin user (username: admin, password: admin123)'))
        else:
            self.stdout.write('Admin user already exists')

        # Create librarian
        librarian, created = User.objects.get_or_create(
            username='librarian',
            defaults={
                'email': 'librarian@library.com',
                'first_name': 'John',
                'last_name': 'Librarian',
                'role': 'librarian',
            }
        )
        if created:
            librarian.set_password('librarian123')
            librarian.save()
            self.stdout.write(self.style.SUCCESS('[OK] Created librarian user (username: librarian, password: librarian123)'))
        else:
            self.stdout.write('Librarian user already exists')

        # Create sample members
        member_data = [
            {'username': 'alice', 'email': 'alice@example.com', 'first_name': 'Alice', 'last_name': 'Johnson'},
            {'username': 'bob', 'email': 'bob@example.com', 'first_name': 'Bob', 'last_name': 'Smith'},
            {'username': 'charlie', 'email': 'charlie@example.com', 'first_name': 'Charlie', 'last_name': 'Brown'},
            {'username': 'diana', 'email': 'diana@example.com', 'first_name': 'Diana', 'last_name': 'Prince'},
        ]

        created_members = []
        for member_info in member_data:
            user, created = User.objects.get_or_create(
                username=member_info['username'],
                defaults={
                    'email': member_info['email'],
                    'first_name': member_info['first_name'],
                    'last_name': member_info['last_name'],
                    'role': 'member',
                }
            )
            if created:
                user.set_password('member123')
                user.save()
                member = Member.objects.create(
                    user=user,
                    member_id=f"MEM{user.id:05d}"
                )
                created_members.append(member)
                self.stdout.write(self.style.SUCCESS(f'[OK] Created member: {user.username} (password: member123)'))
            else:
                try:
                    member = Member.objects.get(user=user)
                    created_members.append(member)
                except Member.DoesNotExist:
                    member = Member.objects.create(
                        user=user,
                        member_id=f"MEM{user.id:05d}"
                    )
                    created_members.append(member)

        # Create sample books
        books_data = [
            {
                'title': 'The Great Gatsby',
                'author': 'F. Scott Fitzgerald',
                'isbn': '9780743273565',
                'publisher': 'Scribner',
                'category': 'Fiction',
                'total_copies': 5,
                'description': 'A classic American novel about the Jazz Age and the American Dream.'
            },
            {
                'title': 'To Kill a Mockingbird',
                'author': 'Harper Lee',
                'isbn': '9780061120084',
                'publisher': 'HarperCollins',
                'category': 'Fiction',
                'total_copies': 4,
                'description': 'A gripping tale of racial injustice and childhood innocence.'
            },
            {
                'title': '1984',
                'author': 'George Orwell',
                'isbn': '9780451524935',
                'publisher': 'Signet Classic',
                'category': 'Science Fiction',
                'total_copies': 6,
                'description': 'A dystopian novel about totalitarianism and surveillance.'
            },
            {
                'title': 'Pride and Prejudice',
                'author': 'Jane Austen',
                'isbn': '9780141439518',
                'publisher': 'Penguin Classics',
                'category': 'Romance',
                'total_copies': 5,
                'description': 'A romantic novel about Elizabeth Bennet and Mr. Darcy.'
            },
            {
                'title': 'The Catcher in the Rye',
                'author': 'J.D. Salinger',
                'isbn': '9780316769488',
                'publisher': 'Little, Brown and Company',
                'category': 'Fiction',
                'total_copies': 3,
                'description': 'A controversial novel about teenage rebellion and alienation.'
            },
            {
                'title': 'Lord of the Flies',
                'author': 'William Golding',
                'isbn': '9780571056866',
                'publisher': 'Faber and Faber',
                'category': 'Fiction',
                'total_copies': 4,
                'description': 'A story about a group of boys stranded on an uninhabited island.'
            },
            {
                'title': 'The Hobbit',
                'author': 'J.R.R. Tolkien',
                'isbn': '9780547928227',
                'publisher': 'Houghton Mifflin Harcourt',
                'category': 'Fantasy',
                'total_copies': 7,
                'description': 'A fantasy novel about Bilbo Baggins and his unexpected journey.'
            },
            {
                'title': 'Brave New World',
                'author': 'Aldous Huxley',
                'isbn': '9780060850524',
                'publisher': 'Harper Perennial',
                'category': 'Science Fiction',
                'total_copies': 4,
                'description': 'A dystopian novel about a futuristic society.'
            },
            {
                'title': 'The Alchemist',
                'author': 'Paulo Coelho',
                'isbn': '9780061122415',
                'publisher': 'HarperOne',
                'category': 'Philosophy',
                'total_copies': 6,
                'description': 'A philosophical novel about following your dreams.'
            },
            {
                'title': 'Sapiens: A Brief History of Humankind',
                'author': 'Yuval Noah Harari',
                'isbn': '9780062316097',
                'publisher': 'Harper',
                'category': 'History',
                'total_copies': 5,
                'description': 'An exploration of how Homo sapiens conquered the world.'
            },
            {
                'title': 'The Art of War',
                'author': 'Sun Tzu',
                'isbn': '9781590302255',
                'publisher': 'Shambhala',
                'category': 'Philosophy',
                'total_copies': 8,
                'description': 'An ancient Chinese military treatise on strategy and tactics.'
            },
            {
                'title': 'The Kite Runner',
                'author': 'Khaled Hosseini',
                'isbn': '9781594480003',
                'publisher': 'Riverhead Books',
                'category': 'Fiction',
                'total_copies': 4,
                'description': 'A powerful story of friendship, betrayal, and redemption.'
            },
            {
                'title': 'The Book Thief',
                'author': 'Markus Zusak',
                'isbn': '9780375831003',
                'publisher': 'Knopf Books',
                'category': 'Historical Fiction',
                'total_copies': 5,
                'description': 'A story set in Nazi Germany, narrated by Death.'
            },
            {
                'title': 'The Hunger Games',
                'author': 'Suzanne Collins',
                'isbn': '9780439023481',
                'publisher': 'Scholastic Press',
                'category': 'Science Fiction',
                'total_copies': 6,
                'description': 'A dystopian novel about a televised fight to the death.'
            },
            {
                'title': 'The Fault in Our Stars',
                'author': 'John Green',
                'isbn': '9780525478812',
                'publisher': 'Dutton Books',
                'category': 'Young Adult',
                'total_copies': 5,
                'description': 'A heart-wrenching love story about two teenagers with cancer.'
            },
        ]

        created_books = []
        for book_data in books_data:
            book, created = Book.objects.get_or_create(
                isbn=book_data['isbn'],
                defaults=book_data
            )
            if created:
                created_books.append(book)
                self.stdout.write(self.style.SUCCESS(f'[OK] Created book: {book.title}'))
            else:
                created_books.append(book)

        # Create some sample issue records
        if created_members and created_books:
            self.stdout.write('Creating sample issue records...')
            for i in range(8):
                member = random.choice(created_members)
                book = random.choice(created_books)
                
                # Only issue if book is available and member can issue
                if book.available_copies > 0 and member.can_issue_book():
                    issue_date = date.today() - timedelta(days=random.randint(1, 30))
                    due_date = issue_date + timedelta(days=14)
                    
                    issue_record = IssueRecord.objects.create(
                        book=book,
                        member=member,
                        issued_by=admin_user,
                        issue_date=issue_date,
                        due_date=due_date,
                        returned=random.choice([True, False])
                    )
                    
                    if not issue_record.returned:
                        book.available_copies -= 1
                        book.save()
                        # Calculate fine if overdue
                        issue_record.calculate_fine()
                    
                    self.stdout.write(f'[OK] Created issue record: {book.title} -> {member.user.username}')

        self.stdout.write(self.style.SUCCESS('\n[SUCCESS] Sample data loaded successfully!'))
        self.stdout.write('\nLogin Credentials:')
        self.stdout.write('  Admin: username=admin, password=admin123')
        self.stdout.write('  Librarian: username=librarian, password=librarian123')
        self.stdout.write('  Members: username=alice/bob/charlie/diana, password=member123')
