import json
from pathlib import Path
from datetime import date, timedelta

DATA_DIR = Path(__file__).parent


class Library:
    BORROW_DAYS = 14
    FINE_PER_DAY = 5

    def __init__(self):
        self.members = {}
        self.books = {}
        self.borrowed = {}       # book_id -> list of loan records
        self.waiting_lists = {}  # book_id -> FIFO list of member IDs
        self.reservations = {}   # (member_id, book_id) -> status
        self.history = []
        self._load_data()

    def _read(self, filename, default):
        path = DATA_DIR / filename
        if not path.exists():
            return default
        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            print(f"Warning: Could not read {filename}; starting with empty data.")
            return default

    def _write(self, filename, data):
        path = DATA_DIR / filename
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def _load_data(self):
        data = self._read("members.txt", [])
        for item in data:
            self.members[item["member_id"]] = item

        data = self._read("books.txt", [])
        for item in data:
            self.books[item["book_id"]] = item

        self.borrowed = self._read("borrowed.txt", {})
        self.waiting_lists = self._read("waiting_lists.txt", {})
        self.reservations = self._read("reservations.txt", {})
        self.history = self._read("history.txt", [])

    def save_data(self):
        self._write("members.txt", list(self.members.values()))
        self._write("books.txt", list(self.books.values()))
        self._write("borrowed.txt", self.borrowed)
        self._write("waiting_lists.txt", self.waiting_lists)
        self._write("reservations.txt", self.reservations)
        self._write("history.txt", self.history)

    def add_member(self, member_id, name, phone):
        member_id = str(member_id)
        if member_id in self.members:
            raise ValueError("Member ID already exists.")
        self.members[member_id] = {
            "member_id": member_id, "name": name, "phone": phone
        }
        self.save_data()
        print("Member added successfully.")

    def add_book(self, book_id, title, author, copies):
        book_id = str(book_id)
        copies = int(copies)
        if copies <= 0:
            raise ValueError("Copies must be greater than zero.")
        if book_id in self.books:
            raise ValueError("Book ID already exists.")
        self.books[book_id] = {
            "book_id": book_id, "title": title, "author": author,
            "total_copies": copies, "available_copies": copies
        }
        self.borrowed[book_id] = []
        self.waiting_lists[book_id] = []
        self.save_data()
        print("Book added successfully.")

    def show_members(self):
        if not self.members:
            print("No members found.")
            return
        for member in self.members.values():
            print(f'{member["member_id"]}: {member["name"]} | {member["phone"]}')

    def show_books(self):
        if not self.books:
            print("No books found.")
            return
        for book in self.books.values():
            print(f'{book["book_id"]}: {book["title"]} by {book["author"]} '
                  f'| Available: {book["available_copies"]}/{book["total_copies"]}')

    def _validate_member_book(self, member_id, book_id):
        member_id, book_id = str(member_id), str(book_id)
        if member_id not in self.members:
            raise ValueError("Member not found.")
        if book_id not in self.books:
            raise ValueError("Book not found.")
        return member_id, book_id

    def reserve_book(self, member_id, book_id):
        member_id, book_id = self._validate_member_book(member_id, book_id)
        key = f"{member_id}|{book_id}"
        if key in self.reservations and self.reservations[key] in ("WAITING", "READY"):
            raise ValueError("This member already has an active reservation.")

        queue = self.waiting_lists.setdefault(book_id, [])
        if self.books[book_id]["available_copies"] > 0 and not queue:
            self.reservations[key] = "READY"
            print("Book is available. You can issue it now.")
        else:
            queue.append(member_id)
            self.reservations[key] = "WAITING"
            print(f"Reservation added. Queue position: {len(queue)}")
        self.save_data()

    def cancel_reservation(self, member_id, book_id):
        member_id, book_id = self._validate_member_book(member_id, book_id)
        key = f"{member_id}|{book_id}"
        if self.reservations.get(key) not in ("WAITING", "READY"):
            raise ValueError("No active reservation found.")
        queue = self.waiting_lists.setdefault(book_id, [])
        if member_id in queue:
            queue.remove(member_id)
        del self.reservations[key]
        self._promote_next(book_id)
        self.save_data()
        print("Reservation cancelled.")

    def _promote_next(self, book_id):
        queue = self.waiting_lists.setdefault(book_id, [])
        if self.books[book_id]["available_copies"] > 0 and queue:
            next_member = queue.pop(0)
            self.reservations[f"{next_member}|{book_id}"] = "READY"
            print(f"Next in queue: member {next_member} can now collect the book.")

    def issue_book(self, member_id, book_id):
        member_id, book_id = self._validate_member_book(member_id, book_id)
        member = self.members[member_id]
        book = self.books[book_id]
        loans = self.borrowed.setdefault(book_id, [])

        active_count = sum(
            1 for records in self.borrowed.values()
            for loan in records if loan["member_id"] == member_id
        )
        if active_count >= 3:
            raise ValueError("Borrowing limit reached (maximum 3 books).")
        if any(loan["member_id"] == member_id for loan in loans):
            raise ValueError("You already borrowed this book.")
        if book["available_copies"] <= 0:
            raise ValueError("No copies available. Please reserve the book.")

        key = f"{member_id}|{book_id}"
        queue = self.waiting_lists.setdefault(book_id, [])
        status = self.reservations.get(key)
        if queue and queue[0] != member_id and status != "READY":
            raise ValueError("Other members are ahead in the waiting list.")
        if status == "WAITING":
            raise ValueError("Your reservation is still waiting.")
        if status == "READY":
            self.reservations.pop(key, None)

        issue_date = date.today()
        due_date = issue_date + timedelta(days=self.BORROW_DAYS)
        loans.append({
            "member_id": member_id,
            "issue_date": issue_date.isoformat(),
            "due_date": due_date.isoformat()
        })
        book["available_copies"] -= 1
        if member_id in queue:
            queue.remove(member_id)
        self.history.append({
            "member_id": member_id, "book_id": book_id,
            "action": "ISSUED", "date": issue_date.isoformat()
        })
        self.save_data()
        print(f'Book issued. Due date: {due_date.isoformat()}')

    def return_book(self, member_id, book_id):
        member_id, book_id = self._validate_member_book(member_id, book_id)
        loans = self.borrowed.setdefault(book_id, [])
        loan = next((x for x in loans if x["member_id"] == member_id), None)
        if loan is None:
            raise ValueError("This member has not borrowed this book.")

        today = date.today()
        due = date.fromisoformat(loan["due_date"])
        overdue_days = max(0, (today - due).days)
        fine = overdue_days * self.FINE_PER_DAY

        loans.remove(loan)
        self.books[book_id]["available_copies"] += 1
        self.history.append({
            "member_id": member_id, "book_id": book_id,
            "action": "RETURNED", "date": today.isoformat(),
            "fine": fine
        })
        self._promote_next(book_id)
        self.save_data()
        print(f"Book returned. Overdue days: {overdue_days}. Fine: Rs. {fine}")

    def show_waiting_list(self, book_id):
        book_id = str(book_id)
        if book_id not in self.books:
            raise ValueError("Book not found.")
        queue = self.waiting_lists.get(book_id, [])
        if not queue:
            print("Waiting list is empty.")
            return
        print("Waiting list (first to last):")
        for position, member_id in enumerate(queue, start=1):
            name = self.members.get(member_id, {}).get("name", "Unknown")
            print(f"{position}. {member_id} - {name}")

    def show_overdue(self):
        today = date.today()
        found = False
        for book_id, loans in self.borrowed.items():
            for loan in loans:
                due = date.fromisoformat(loan["due_date"])
                if today > due:
                    found = True
                    days = (today - due).days
                    member = self.members.get(loan["member_id"], {})
                    book = self.books.get(book_id, {})
                    print(f'{member.get("name", loan["member_id"])} - '
                          f'{book.get("title", book_id)} - {days} days overdue '
                          f'- Fine: Rs. {days * self.FINE_PER_DAY}')
        if not found:
            print("No overdue books.")

    def member_history(self, member_id):
        member_id = str(member_id)
        if member_id not in self.members:
            raise ValueError("Member not found.")
        records = [x for x in self.history if x["member_id"] == member_id]
        if not records:
            print("No history for this member.")
            return
        for item in records:
            title = self.books.get(item["book_id"], {}).get("title", item["book_id"])
            print(f'{item["date"]} | {item["action"]} | {title}'
                  + (f' | Fine: Rs. {item["fine"]}' if "fine" in item else ""))

    def show_member_borrowed(self, member_id):
        member_id = str(member_id)
        if member_id not in self.members:
            raise ValueError("Member not found.")
        print(f'Borrowed books by {self.members[member_id]["name"]}:')
        found = False
        for book_id, loans in self.borrowed.items():
            for loan in loans:
                if loan["member_id"] == member_id:
                    found = True
                    print(self.books[book_id]["title"], "| Due:", loan["due_date"])
        if not found:
            print("No active borrowed books.")
