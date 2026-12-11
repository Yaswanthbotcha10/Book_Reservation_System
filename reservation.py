from datetime import date


class Reservation:
    def __init__(self, member_id, book_id):
        self.member_id = str(member_id)
        self.book_id = str(book_id)
        self.reservation_date = date.today().isoformat()
        self.status = "WAITING"
