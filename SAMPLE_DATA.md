# Sample Data Guide

This project includes a management command to load sample data for testing and demonstration purposes.

## Loading Sample Data

Run the following command to load sample data:

```bash
cd backend
.\venv\Scripts\Activate.ps1  # Windows
# or
source venv/bin/activate     # Mac/Linux

python manage.py load_sample_data
```

## What Gets Created

### Users
- **Admin User**
  - Username: `admin`
  - Password: `admin123`
  - Role: Admin (full access)

- **Librarian User**
  - Username: `librarian`
  - Password: `librarian123`
  - Role: Librarian

- **Member Users** (4 members)
  - Usernames: `alice`, `bob`, `charlie`, `diana`
  - Password: `member123` (for all)
  - Role: Member

### Books (15 sample books)
The script creates 15 popular books across different categories:
- Fiction (The Great Gatsby, To Kill a Mockingbird, etc.)
- Science Fiction (1984, Brave New World, The Hunger Games)
- Fantasy (The Hobbit)
- Romance (Pride and Prejudice)
- Philosophy (The Alchemist, The Art of War)
- History (Sapiens)
- Young Adult (The Fault in Our Stars)
- And more...

### Issue Records
The script also creates 8 sample issue records showing:
- Books issued to different members
- Some returned, some still active
- Various issue dates and due dates
- Automatic fine calculation for overdue books

## Using Sample Data

1. **Login as Admin**
   - Go to http://localhost:3000
   - Login with: `admin` / `admin123`
   - Access admin dashboard to manage everything

2. **Login as Librarian**
   - Login with: `librarian` / `librarian123`
   - Can manage books and issue records

3. **Login as Member**
   - Login with: `alice` / `member123` (or bob, charlie, diana)
   - Browse books and issue/return them

## Resetting Sample Data

To reload sample data (will skip existing users/books):

```bash
python manage.py load_sample_data
```

The script uses `get_or_create`, so it won't duplicate existing data.

## Customizing Sample Data

Edit `backend/library/management/commands/load_sample_data.py` to:
- Add more books
- Create more users
- Adjust issue records
- Change default passwords

## Notes

- Sample data uses SQLite database (no PostgreSQL required)
- All passwords are simple for testing (change in production!)
- Books have realistic ISBNs, descriptions, and categories
- Issue records include both returned and active books
