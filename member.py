class Person:
    def __init__(self, name, phone):
        self.name = name
        self.phone = phone


class Member(Person):
    BORROW_LIMIT = 3

    def __init__(self, member_id, name, phone):
        super().__init__(name, phone)
        self.member_id = str(member_id)
        self.borrowed_books = []

    def can_borrow(self):
        return len(self.borrowed_books) < self.BORROW_LIMIT
