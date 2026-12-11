BOOK RESERVATION AND WAITING LIST SYSTEM
========================================

Requirements:
- Python 3.8 or later
- No external libraries required

How to run:
1. Extract this folder.
2. Open Command Prompt / Terminal in this folder.
3. Run: python main.py

Suggested first test:
1. Add member: M101, Yaswanth, 9876543210
2. Add book: B101, Python Basics, Author Name, 1 copy
3. Add member: M102, Vamsi, 9876543211
4. Issue B101 to M101.
5. Reserve B101 for M102.
6. Return B101 from M101.
7. Check the waiting list / member history.
8. Issue B101 to M102.

Rules:
- Maximum 3 active borrowed books per member.
- Loan period: 14 days.
- Fine: Rs. 5 per overdue day.
- Waiting list follows FIFO (first-in, first-out).
- Data is stored in TXT files as JSON-formatted text.
- Fine is calculated and displayed when a book is returned and in overdue reports.
