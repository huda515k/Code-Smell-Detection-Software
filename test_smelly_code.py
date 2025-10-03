"""
Unit Tests for Smelly Code
Tests for the deliberately smelly Library Management System.
These tests verify the code works correctly despite containing code smells.
"""

import unittest
import datetime
from smelly_code import LibraryManager


class TestLibraryManager(unittest.TestCase):
    """Test cases for the LibraryManager class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.library = LibraryManager()
        
        # Add test members
        self.library.add_member(1, "John Doe", "john@email.com", "123-456-7890")
        self.library.add_member(2, "Jane Smith", "jane@email.com", "098-765-4321")
        
        # Add test books
        self.library.add_book("978-0134685991", "Effective Java", "Joshua Bloch", "Programming", 2018)
        self.library.add_book("978-0596009205", "Head First Design Patterns", "Eric Freeman", "Programming", 2004)
    
    def test_add_member_success(self):
        """Test successful member addition."""
        result = self.library.add_member(3, "Alice Johnson", "alice@email.com", "555-123-4567")
        self.assertTrue(result[0])
        self.assertEqual(result[1], "Member added successfully")
        self.assertEqual(len(self.library.members), 3)
    
    def test_add_book_success(self):
        """Test successful book addition."""
        result = self.library.add_book("978-1234567890", "Test Book", "Test Author", "Fiction", 2020)
        self.assertTrue(result[0])
        self.assertEqual(result[1], "Book added successfully")
        self.assertEqual(len(self.library.books), 3)
    
    def test_add_book_validation_failures(self):
        """Test book addition validation failures."""
        # Test title too short
        result = self.library.add_book("978-1234567890", "AB", "Test Author", "Fiction", 2020)
        self.assertFalse(result[0])
        self.assertEqual(result[1], "Title too short")
        
        # Test author name too short
        result = self.library.add_book("978-1234567890", "Test Book", "A", "Fiction", 2020)
        self.assertFalse(result[0])
        self.assertEqual(result[1], "Author name too short")
        
        # Test invalid publication year
        result = self.library.add_book("978-1234567890", "Test Book", "Test Author", "Fiction", 1400)
        self.assertFalse(result[0])
        self.assertEqual(result[1], "Invalid publication year")
    
    def test_process_book_loan_success(self):
        """Test successful book loan processing."""
        loan_date = datetime.datetime.now()
        result = self.library.process_book_loan(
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
        
        self.assertTrue(result[0])
        self.assertEqual(result[1], "Loan processed successfully")
        self.assertEqual(len(self.library.loans), 1)
        self.assertFalse(self.library.books[0]['available'])
    
    def test_process_book_loan_member_not_found(self):
        """Test book loan with non-existent member."""
        loan_date = datetime.datetime.now()
        result = self.library.process_book_loan(
            member_id=999,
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
        
        self.assertFalse(result[0])
        self.assertEqual(result[1], "Member not found")
    
    def test_process_book_loan_book_not_available(self):
        """Test book loan when book is not available."""
        # First, loan the book
        loan_date = datetime.datetime.now()
        self.library.process_book_loan(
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
        
        # Try to loan the same book again
        result = self.library.process_book_loan(
            member_id=2,
            book_isbn="978-0134685991",
            loan_date=loan_date,
            special_member_type="premium",
            member_credit_score=750,
            member_age=25,
            member_address="456 Oak St",
            member_phone="098-765-4321",
            emergency_contact="555-123-4567",
            loan_duration_override=None
        )
        
        self.assertFalse(result[0])
        self.assertEqual(result[1], "Book not available")
    
    def test_return_book_success(self):
        """Test successful book return."""
        # First, loan a book
        loan_date = datetime.datetime.now()
        self.library.process_book_loan(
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
        
        # Return the book
        result = self.library.return_book(1, "978-0134685991")
        self.assertTrue(result[0])
        self.assertEqual(result[1], "Book returned successfully")
        self.assertTrue(self.library.books[0]['available'])
        self.assertTrue(self.library.loans[0]['returned'])
    
    def test_calculate_member_fees_no_fees(self):
        """Test member fee calculation with no outstanding fees."""
        fees = self.library.calculate_member_fees(1)
        self.assertEqual(fees, 0)
    
    def test_get_member_loan_history_empty(self):
        """Test getting loan history for member with no loans."""
        history = self.library.get_member_loan_history(1)
        self.assertEqual(len(history), 0)
    
    def test_get_member_loan_history_with_loans(self):
        """Test getting loan history for member with loans."""
        # Create a loan
        loan_date = datetime.datetime.now()
        self.library.process_book_loan(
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
        
        # Get loan history
        history = self.library.get_member_loan_history(1)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['member_id'], 1)
        self.assertEqual(history[0]['book_isbn'], "978-0134685991")


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
