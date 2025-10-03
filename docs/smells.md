# Code Smells Documentation

This document lists each code smell intentionally introduced in the smelly code with file locations, line ranges, and justifications.

## File: smelly_code.py

### 1. Long Method
**Location**: Lines 26-122  
**Method**: `process_book_loan()`  
**Justification**: This method is intentionally made very long (97 lines) to demonstrate the Long Method smell. It handles member validation, book validation, loan limit checking, special member privileges, credit score validation, age-based validation, loan creation, book status updates, notification creation, member statistics updates, and logging all in one method.

### 2. God Class (Blob)
**Location**: Lines 10-271  
**Class**: `LibraryManager`  
**Justification**: This class violates the Single Responsibility Principle by handling books, members, loans, notifications, reporting, and database operations all in one massive class. It has 8 methods and 262 lines, making it a classic "God Class" that does everything.

### 3. Duplicated Code
**Location**: Multiple locations
- Lines 29-33 (member finding logic)
- Lines 126-130 (similar member finding logic)  
- Lines 152-156 (similar member finding logic)
- Lines 215-219 (similar member finding logic)
**Justification**: The same member-finding logic is repeated in multiple methods (`process_book_loan`, `calculate_member_fees`, `get_member_loan_history`, `return_book`) instead of being extracted into a helper method.

### 4. Large Parameter List
**Location**: Lines 26-26  
**Method**: `process_book_loan()`  
**Parameters**: 11 parameters (member_id, book_isbn, loan_date, special_member_type, member_credit_score, member_age, member_address, member_phone, emergency_contact, loan_duration_override)  
**Justification**: This method has far too many parameters (11), making it difficult to call and maintain. Many of these parameters could be grouped into objects or made optional.

### 5. Magic Numbers
**Location**: Multiple locations throughout the file
- Line 21: `0.50` (late fee rate)
- Line 22: `14` (max loan days)
- Line 23: `5` (max books per member)
- Line 60: `5` (duplicate of max books per member)
- Line 65: `30` (premium member max duration)
- Line 67: `21` (student member max duration)
- Line 69: `28` (senior member max duration)
- Line 71: `14` (duplicate of max loan days)
- Line 74: `600` (credit score threshold)
- Line 75: `7` (reduced duration for low credit)
- Line 78: `18` (age threshold)
- Line 79: `10` (reduced duration for minors)
- Line 145: `0.50` (duplicate late fee rate)
- Line 184: `3` (minimum title length)
- Line 187: `2` (minimum author name length)
- Line 190: `1500`, `2024` (publication year bounds)
- Line 260: `0.50` (duplicate late fee rate)
**Justification**: These magic numbers are hardcoded throughout the code instead of being defined as named constants, making the code difficult to maintain and understand.

### 6. Feature Envy
**Location**: Lines 170-198  
**Method**: `add_book()`  
**Justification**: This method is more interested in the book data object than in library management operations. It directly manipulates book properties like `title`, `author`, `publication_year`, and `date_added` instead of encapsulating this logic within a Book class. The method shows excessive interest in the book object's internal structure rather than focusing on library management concerns.

## Summary
All six required code smells have been intentionally introduced in the `smelly_code.py` file to create a realistic example of problematic code that the detection application can identify and analyze.
