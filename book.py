class Book:
    def __init__(self, book_id, title, author, total_copies=1):
        self.book_id = str(book_id)
        self.title = title
        self.author = author
        self.total_copies = int(total_copies)
        self.available_copies = int(total_copies)

    def is_available(self):
        return self.available_copies > 0
