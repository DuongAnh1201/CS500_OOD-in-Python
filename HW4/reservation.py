from expedition import ExpeditionWindow
from person import Customer
from gears import Gear, GearRequest
from interface import ReservationStatus
class Reservation:
    def __init__(self, customer: Customer, expedition_reservation: ExpeditionWindow, gear_requests: list[GearRequest], created_at: str, status: ReservationStatus = ReservationStatus.PENDING, reservation_id:str = ""):
        self.__id = "reservation" + str(id(self))
        self.__customer = customer
        self.__expedition_reservation = expedition_reservation
        self.__gear_requests = []
        for request in gear_requests:
            self.__gear_requests.append(request)
        self.__status = status
        self.__created_at = created_at
        if reservation_id != "":
            self.__id = reservation_id

    def change_status(self, status: ReservationStatus) -> None:
        old_status = self.__status
        self.__status = status
        print(f"The status has been changed from {old_status} to {self.__status}")

    def add_gear_request(self, gear_request: GearRequest):
        if isinstance(gear_request, GearRequest):
            self.__gear_requests.append(gear_request)
            print(f"Add a new gear request: {gear_request}")
        else:
            print(f"{gear_request} is not a GearRequest object")
    
    def to_row(self) -> tuple:
        reservation = (self.__id, self.__customer, self.__expedition_reservation, self.__gear_requests, self.__created_at, self.__status)
        return reservation

    @staticmethod
    def from_row(reservation: tuple):
        id, customer, expedition_reservation, gear_requests, created_at, status = reservation
        return Reservation(customer, expedition_reservation, gear_requests, created_at, status, id)

    @property
    def id(self):
        return self.__id    

    @property
    def expedition_reservation(self):
        return self.__expedition_reservation

    @expedition_reservation.setter
    def expedition_reservation(self, new_window: ExpeditionWindow):
        self.__expedition_reservation = new_window

    @property
    def gear_requests(self):
        return self.__gear_requests

    def remove_gear_request(self, gear_request_id: str) -> GearRequest|None:
        '''take the request out of this reservation and return it, or None if it is not here'''
        for request in self.__gear_requests:
            if request.id == gear_request_id:
                self.__gear_requests.remove(request)
                print(f"Remove gear request {gear_request_id} successfully")
                return request
        return None
    
    @property
    def status(self):
        return self.__status
    @status.setter
    def status(self, new_status):
        self.__status = new_status

    @property
    def customer(self):
        return self.__customer

