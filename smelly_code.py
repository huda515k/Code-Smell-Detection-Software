"""
Library Management System - Deliberately Smelly Code
This code intentionally includes 6 code smells for testing purposes.
"""

import datetime
from typing import List, Dict, Any


class LibraryManager:
    """
    GOD CLASS (BLOB) - This class does everything: manages books, members, loans, 
    notifications, reporting, and database operations all in one massive class.
    """
    
    def __init__(self):
        self.books = []
        self.members = []
        self.loans = []
        self.notifications = []
        self.late_fee_rate = 0.50  # MAGIC NUMBER - should be configurable
        self.max_loan_days = 14    # MAGIC NUMBER - should be configurable
        self.max_books_per_member = 5  # MAGIC NUMBER - should be configurable
        
    # LONG METHOD - This method is way too long and does too many things
    def process_book_loan(self, member_id, book_isbn, loan_date, special_member_type, 
                         member_credit_score, member_age, member_address, member_phone,
                         emergency_contact, loan_duration_override):  # LARGE PARAMETER LIST
        """Process a book loan with extensive validation and logging."""
        
        # Find member
        member = None
        for m in self.members:
            if m['id'] == member_id:
                member = m
                break
        
        if not member:
            return False, "Member not found"
            
        # Find book
        book = None
        for b in self.books:
            if b['isbn'] == book_isbn:
                book = b
                break
                
        if not book:
            return False, "Book not found"
            
        if not book['available']:
            return False, "Book not available"
            
        # Check member loan limit
        current_loans = 0
        for loan in self.loans:
            if loan['member_id'] == member_id and not loan['returned']:
                current_loans += 1
                
        if current_loans >= 5:  # MAGIC NUMBER - duplicate of max_books_per_member
            return False, "Maximum loans exceeded"
            
        # Validate special member privileges
        if special_member_type == "premium":
            max_duration = 30  # MAGIC NUMBER
        elif special_member_type == "student":
            max_duration = 21  # MAGIC NUMBER
        elif special_member_type == "senior":
            max_duration = 28  # MAGIC NUMBER
        else:
            max_duration = 14  # MAGIC NUMBER - duplicate of max_loan_days
            
        # Credit score validation
        if member_credit_score < 600:  # MAGIC NUMBER
            max_duration = min(max_duration, 7)  # MAGIC NUMBER
            
        # Age-based validation
        if member_age < 18:  # MAGIC NUMBER
            max_duration = min(max_duration, 10)  # MAGIC NUMBER
            
        # Override duration if provided
        if loan_duration_override:
            max_duration = loan_duration_override
            
        # Create loan record
        loan = {
            'id': len(self.loans) + 1,
            'member_id': member_id,
            'book_isbn': book_isbn,
            'loan_date': loan_date,
            'due_date': loan_date + datetime.timedelta(days=max_duration),
            'returned': False,
            'return_date': None
        }
        
        # Update book status
        book['available'] = False
        book['loaned_to'] = member_id
        book['loan_date'] = loan_date
        
        # Add to loans
        self.loans.append(loan)
        
        # Create notification
        notification = {
            'member_id': member_id,
            'message': f"Book '{book['title']}' loaned successfully",
            'date': loan_date,
            'type': 'loan_confirmation'
        }
        self.notifications.append(notification)
        
        # Update member statistics
        if 'total_loans' not in member:
            member['total_loans'] = 0
        member['total_loans'] += 1
        member['last_activity'] = loan_date
        
        # Log the transaction
        print(f"Loan processed: Member {member_id}, Book {book_isbn}, Due {loan['due_date']}")
        
        return True, "Loan processed successfully"
    
    # DUPLICATED CODE - Similar logic as in process_book_loan for finding members
    def calculate_member_fees(self, member_id):
        """Calculate outstanding fees for a member."""
        # Find member - DUPLICATED CODE
        member = None
        for m in self.members:
            if m['id'] == member_id:
                member = m
                break
                
        if not member:
            return 0
            
        total_fees = 0
        current_date = datetime.datetime.now()
        
        # Check all loans for this member
        for loan in self.loans:
            if loan['member_id'] == member_id and not loan['returned']:
                if current_date > loan['due_date']:
                    days_late = (current_date - loan['due_date']).days
                    fee = days_late * 0.50  # MAGIC NUMBER - duplicate of late_fee_rate
                    total_fees += fee
                    
        return total_fees
    
    # DUPLICATED CODE - Similar logic as above for finding members
    def get_member_loan_history(self, member_id):
        """Get loan history for a member."""
        # Find member - DUPLICATED CODE  
        member = None
        for m in self.members:
            if m['id'] == member_id:
                member = m
                break
                
        if not member:
            return []
            
        member_loans = []
        for loan in self.loans:
            if loan['member_id'] == member_id:
                member_loans.append(loan)
                
        return member_loans
    
    def add_book(self, isbn, title, author, category, publication_year):
        """Add a new book to the library."""
        # FEATURE ENVY - This method is more interested in book data than library operations
        book_data = {
            'isbn': isbn,
            'title': title,
            'author': author,
            'category': category,
            'publication_year': publication_year,
            'available': True,
            'total_loans': 0
        }
        
        # Feature envy - asking book data for its properties instead of encapsulating
        if len(book_data['title']) < 3:  # MAGIC NUMBER
            return False, "Title too short"
            
        if len(book_data['author']) < 2:  # MAGIC NUMBER  
            return False, "Author name too short"
            
        if book_data['publication_year'] < 1500 or book_data['publication_year'] > 2024:  # MAGIC NUMBERS
            return False, "Invalid publication year"
            
        # More feature envy - manipulating book data directly
        book_data['date_added'] = datetime.datetime.now()
        book_data['last_updated'] = datetime.datetime.now()
        
        self.books.append(book_data)
        return True, "Book added successfully"
    
    def add_member(self, member_id, name, email, phone):
        """Add a new member to the library."""
        member = {
            'id': member_id,
            'name': name,
            'email': email,
            'phone': phone,
            'join_date': datetime.datetime.now(),
            'active': True
        }
        self.members.append(member)
        return True, "Member added successfully"
    
    # DUPLICATED CODE - Similar member finding logic again
    def return_book(self, member_id, book_isbn):
        """Process book return."""
        # Find member - DUPLICATED CODE
        member = None
        for m in self.members:
            if m['id'] == member_id:
                member = m
                break
                
        if not member:
            return False, "Member not found"
        
        # Find active loan
        loan = None
        for l in self.loans:
            if (l['member_id'] == member_id and 
                l['book_isbn'] == book_isbn and 
                not l['returned']):
                loan = l
                break
                
        if not loan:
            return False, "No active loan found"
            
        # Update loan
        loan['returned'] = True
        loan['return_date'] = datetime.datetime.now()
        
        # Update book
        for book in self.books:
            if book['isbn'] == book_isbn:
                book['available'] = True
                book['loaned_to'] = None
                book['total_loans'] += 1
                break
                
        return True, "Book returned successfully"
    
    def generate_overdue_report(self):
        """Generate report of overdue books."""
        current_date = datetime.datetime.now()
        overdue_loans = []
        
        for loan in self.loans:
            if not loan['returned'] and current_date > loan['due_date']:
                days_overdue = (current_date - loan['due_date']).days
                fee = days_overdue * 0.50  # MAGIC NUMBER - duplicate again
                
                loan_info = {
                    'member_id': loan['member_id'],
                    'book_isbn': loan['book_isbn'],
                    'days_overdue': days_overdue,
                    'fee': fee,
                    'due_date': loan['due_date']
                }
                overdue_loans.append(loan_info)
                
        return overdue_loans


# Example usage and test data
if __name__ == "__main__":
    library = LibraryManager()
    
    # Add some test data
    library.add_member(1, "John Doe", "john@email.com", "123-456-7890")
    library.add_member(2, "Jane Smith", "jane@email.com", "098-765-4321")
    
    library.add_book("978-0134685991", "Effective Java", "Joshua Bloch", "Programming", 2018)
    library.add_book("978-0596009205", "Head First Design Patterns", "Eric Freeman", "Programming", 2004)
    
    # Process some loans
    loan_date = datetime.datetime.now()
    result = library.process_book_loan(
        member_id=1,
        book_isbn="978-0134685991", 
        loan_date=loan_date,
        special_member_type="premium",
        member_credit_score=750,
        member_age=25,
        member_address="123 Main St",
        member_phone="123-456-7890",
        emergency_contact="987-654-3210",
        loan_duration_override=None
    )
    
    print(f"Loan result: {result}")
    print(f"Member fees: ${library.calculate_member_fees(1):.2f}")