from reservation import Reservation
from expedition import ExpeditionFactory, ExpeditionWindow
from gears import Gear, GearRequest
from interface import BaseRegistry, GearRequestStatus, Repository, ReservationStatus
from repository import CustomerRepository, ExpeditionReservationRepository, GuideRepository, InventoryRepository, ReservationRepository
from person import Customer, Guide
class InventoryRegistry(BaseRegistry):
    def __init__(self, repository: InventoryRepository):
        self.__repo = repository

    def add(self, gear: Gear) -> None:
        self.__repo.save(gear)
        
    def get_by_id(self, gear_ID) -> Gear:
        gear = self.__repo.find_by_id(gear_ID)
        return gear

    def get_all(self) -> list[Gear|None]:
        gears = self.__repo.find_all()
        return gears

    def update(self, gear: Gear) -> None:
        self.__repo.update(gear)

    def delete(self, gear_id: str) -> None:
        self.__repo.delete(gear_id)

    def find_by_type(self, gear_type: str) -> list:
        gears = self.get_all()
        result = []
        for gear in gears:
            if gear.gear_type == gear_type:
                result.append(gear)

        return result

    def find_available(self, gear_type: str, dates: list[str]) -> list:
        gears: Gear = self.find_by_type(gear_type)
        result = []
        for gear in gears:
            if gear.is_free(dates):
                result.append(gear)
        return result

    def find_needs_maintenance(self, threshold: float) -> list:
        gears = self.get_all()
        result = []
        for gear in gears:
            if gear.condition_ratings <= threshold:
                result.append(gear)
        return result

    def update_condition(self, gear_id: str, rating: float) -> None:
        gear = self.get_by_id(gear_id)
        if gear is None:
            print(f"Gear {gear_id} not found")
            return None
        gear.condition_ratings = rating 
        self.update(gear)

    def set_available(self, gear_id: str, avail: bool) -> None:
        gear = self.get_by_id(gear_id)
        if gear is None:
            print(f"Gear {gear_id} not found")
            return None
        gear.set_available(avail)
        self.update(gear)

    def add_maintenance_record(self, gear_id, record: str) -> None:
        gear = self.get_by_id(gear_id)
        if gear is None:
            print(f"Gear {gear_id} not found")
            return None
        gear.add_maintenance_record(record)
        self.update(gear)

    def get_maintenance_record(self, gear_id) -> str|None:
        gear = self.get_by_id(gear_id)
        if gear is None:
            print(f"Gear {gear_id} not found")
            return None
        record = gear.maintenance_records
        return record

    def allocate_gear(self, gear_request: GearRequest, dates: list[str]) -> bool:
        free_gears = self.find_available(gear_request.gear_type, dates)
        if len(free_gears) < gear_request.quantity:
            gear_request.change_status(GearRequestStatus.REJECTED)
            return False
        for i in range(gear_request.quantity):
            gear = free_gears[i]
            gear.book(dates)
            self.update(gear)
            gear_request.add_gear_id(gear.id)
        gear_request.book(dates)
        gear_request.change_status(GearRequestStatus.APPROVED)
        return True


    def release_gear(self, gear_request: GearRequest, dates: list[str]) -> bool:
        if len(gear_request.gear_ids) == 0:
            return False
        for gear_id in gear_request.gear_ids:
            gear = self.get_by_id(gear_id)
            if gear is None:
                continue
            gear.release(dates)
            self.update(gear)
        gear_request.release(dates)
        if len(gear_request.booked_dates) == 0:
            gear_request.clear_gear_ids()
            gear_request.change_status(GearRequestStatus.CLOSED)
        return True
            
class CustomerRegistry(BaseRegistry):
    def __init__(self, repository: CustomerRepository):
        self.__repo = repository
    
    def add(self, customer: Customer):
        self.__repo.save(customer)

    def get_by_id(self, obj_id)-> Customer:
        customer = self.__repo.find_by_id(obj_id)
        return customer

    def get_all(self) -> list[Customer]:
        return self.__repo.find_all()

    def update(self, customer: Customer) -> None:
        self.__repo.update(customer)

    def delete(self, customer_id: str) -> None:
        self.__repo.delete(customer_id)

    def find_by_email(self, email) -> Customer|None:
        customers = self.get_all()
        for customer in customers:
            if customer.email == email:
                return customer
        return None
    
class GuideRegistry(BaseRegistry):
    def __init__(self, repository: GuideRepository):
        self.__repo = repository

    def add(self, guide: Guide):
        self.__repo.save(guide)

    def get_by_id(self, obj_id) -> Guide:
        guide = self.__repo.find_by_id(obj_id)
        return guide

    def get_all(self) -> list[Guide]:
        return self.__repo.find_all()

    def update(self, guide: Guide) -> None:
        self.__repo.update(guide)

    def delete(self, guide_id: str) -> None:
        self.__repo.delete(guide_id)

    def add_skill(self, guide_id: str, skill: str, level: str) -> None:
        guide = self.get_by_id(guide_id)
        if guide is None:
            print(f"Guide {guide_id} not found")
            return None
        guide.add_technical_skill(skill, level)
        self.update(guide)

    def remove_skill(self, guide_id: str, skill: str) -> None:
        guide = self.get_by_id(guide_id)
        if guide is None:
            print(f"Guide {guide_id} not found")
            return None
        guide.remove_technical_skill(skill)
        self.update(guide)

    def add_availability(self, guide_id: str, dates: list[str]) -> None:
        guide = self.get_by_id(guide_id)
        if guide is None:
            print(f"Guide {guide_id} not found")
            return None
        for date in dates:
            guide.add_availability(date)
        self.update(guide)
        
    def remove_availability(self, guide_id, dates: list[str]) -> None:
        guide = self.get_by_id(guide_id)
        if guide is None:
            print(f"Guide {guide_id} not found")
            return None
        for date in dates:
            guide.remove_availability(date)
        self.update(guide)

    def find_by_skill(self, skill: str, level: str = None) -> list[Guide| None]:
        guides = self.get_all()
        result = []
        for guide in guides:
            skill_level = guide.get_skill_level(skill)
            if skill_level:
                if level == None:
                    result.append(guide)
                elif skill_level == level:
                    result.append(guide)
        return result

    def find_available(self, dates: list[str]) -> list[Guide]:
        guides = self.get_all()
        result = []
        for guide in guides:
            flag = True
            for date in dates:
                if not guide.is_avail(date):
                    flag = False
                    break
            if flag == True:
                result.append(guide)
        return result

    def find_qualified(self, window: ExpeditionWindow, dates: list[str]) -> list[Guide]:
        '''guides free on every one of the trip days and with every skill the trip needs, at the exact level'''
        required_skills = window.get_required_skills()
        guides = self.find_available(dates)
        result = []
        for guide in guides:
            qualified = True
            for skill, level in required_skills.items():
                if guide.get_skill_level(skill) != level:
                    qualified = False
                    break
            if qualified:
                result.append(guide)
        return result

class ExpeditionRegistry(BaseRegistry):
    def __init__(self, repository: ExpeditionReservationRepository, guide_registry: GuideRegistry) -> None:
        self.__repo = repository
        self.__guide_registry = guide_registry
        self.__factory = ExpeditionFactory()

    def add(self, window: ExpeditionWindow) -> None:
        self.__repo.save(window)

    def get_by_id(self, obj_id) -> ExpeditionWindow:
        return self.__repo.find_by_id(obj_id)

    def get_all(self) -> list[ExpeditionWindow]:
        return self.__repo.find_all()

    def update(self, window: ExpeditionWindow) -> None:
        self.__repo.update(window)
        
    def delete(self, window_id) -> None:
        self.__repo.delete(window_id)

    def find_by_season(self, season_name: str) -> list[ExpeditionWindow]:
        windows = self.get_all()
        result = []
        for window in windows: 
            if window.season_name == season_name:  
                result.append(window)
        return result

    def find_by_date(self, date: str) -> list[ExpeditionWindow]:
        windows = self.get_all()
        result = []
        for window in windows:
            if window.start_date <= date <= window.end_date:
                result.append(window)
        return result

    def get_upcoming(self, today: str) -> list[ExpeditionWindow]:
        windows = self.get_all()
        result = []
        for window in windows:
            if window.start_date >= today:
                result.append(window)
        return result

    def has_overlap(self, window_compare: ExpeditionWindow) -> bool:
        windows = self.get_all()
        for window in windows:
            if window.id == window_compare.id:
                continue
            if window.end_date<window_compare.start_date or window.start_date>window_compare.end_date:
                continue
            else:
                return True
        return False

    def add_difficulty(self, window_id: str, trip_type: str) ->  None:
        window = self.get_by_id(window_id)
        if window is None:
            print(f"Window {window_id} not found")
            return None
        new_window = self.__factory.create_trip(trip_type, window)
        self.update(new_window)

    def assign_guide(self, window_id: str, guide_id: str, dates: list[str]) -> bool:
        window = self.get_by_id(window_id)
        guide = self.__guide_registry.get_by_id(guide_id)
        if window is None or guide is None:
            return False
        # the guide must be free on every trip day and have the skills the trip needs
        qualified_ids = []
        for qualified_guide in self.__guide_registry.find_qualified(window, dates):
            qualified_ids.append(qualified_guide.id)
        if guide.id not in qualified_ids:
            return False
        old_guide = window.guide
        if old_guide is not None:
            self.__guide_registry.add_availability(old_guide.id, dates)
        self.__guide_registry.remove_availability(guide.id, dates)
        window.assign_guide(guide)
        self.update(window)
        return True

class ReservationRegistry(BaseRegistry):
    def __init__(self, repository: ReservationRepository, expedition_registry: ExpeditionRegistry, inventory_registry: InventoryRegistry, customer_registry: CustomerRegistry):
        self.__repo = repository
        self.__expedition_registry = expedition_registry
        self.__inventory_registry = inventory_registry
        self.__customer_registry = customer_registry
    def add(self, reservation: Reservation):
        self.__repo.save(reservation)

    def get_by_id(self, obj_id) -> Reservation:
        return self.__repo.find_by_id(obj_id)

    def get_all(self) -> list[Reservation]:
        return self.__repo.find_all()

    def update(self, obj) -> None:
        self.__repo.update(obj)

    def delete(self, reservation_id: str) -> None:
        self.__repo.delete(reservation_id)

    def make_reservation(self, customer: Customer, window: ExpeditionWindow, today: str) -> Reservation:
        reservation = Reservation(customer, window, gear_requests = [], created_at = today)
        if window.max_capacity > 0: 
            reservation = Reservation(customer, window, gear_requests = [], created_at = today)
            window.max_capacity = window.max_capacity - 1
            self.add(reservation)
            self.__expedition_registry.update(window)
        return reservation

    def cancel_reservation(self, reservation_id: str) -> None:
        reservation = self.get_by_id(reservation_id)
        reservation.status = ReservationStatus.CANCEL
        window = reservation.expedition_reservation
        window.max_capacity = window.max_capacity+1
        self.update(reservation)
        self.__expedition_registry.update(window)

    def promote_from_waiting_list(self, window_id: str) -> None:
        window = self.__expedition_registry.get_by_id(window_id)
        if window.max_capacity<= 0:
            print("The window is full, cannot add anyone else")
            return None
        reservations = self.get_all()
        for reservation in reservations:
            if reservation.expedition_reservation == window and reservation.status == ReservationStatus.PENDING:
                reservation.status = ReservationStatus.CONFIRMED
                window.max_capacity -= 1
                print("Promote successfully")
                self.update(reservation)
                self.__expedition_registry.update(window)

    def find_by_customer(self, customer_id: str) -> list[Reservation]:
        reservations = self.get_all()
        customer: Customer = self.__customer_registry.get_by_id(customer_id)
        result = []
        for reservation in reservations:
            if reservation.customer == customer:
                result.append(reservation)

        return result

    def find_by_window(self, window_id: str) -> list[Reservation]:
        reservations = self.get_all()
        window: ExpeditionWindow = self.__expedition_registry.get_by_id(window_id)
        result = []
        for reservation in reservations:
            if reservation.expedition_reservation == window:
                result.append(window)
        return result

    def is_full(self, window_id: str) -> bool:
        window: ExpeditionWindow = self.__expedition_registry.get_by_id(window_id)
        return window.max_capacity<= 0
    
    def get_waiting_list(self, window_id: str) -> list[Reservation]:
        reservations = self.get_all()
        window: ExpeditionWindow = self.__expedition_registry.get_by_id(window_id)
        result = []
        for reservation in reservations:
            if reservation.expedition_reservation == window and reservation.status == ReservationStatus.PENDING:
                result.append(reservation)
        return result

    def reschedule_reservation(self, reservation_id: str, new_window_id: str) -> None:
        reservation = self.get_by_id(reservation_id)
        window = self.get_by_id(new_window_id)
        reservation.expedition_reservation = window
        
        self.update(reservation)

    def add_gear_request(self, reservation_id: str, gear_request: GearRequest) -> None:
        reservation = self.get_by_id(reservation_id)
        reservation.add_gear_request(gear_request)
        gear_request.change_status(GearRequestStatus.PENDING)
        self.__inventory_registry.update(gear_request)
        self.update(reservation)
        
    def remove_gear_request(self, reservation_id, gear_request_id: str) -> None: 
        reservation = self.get_by_id(reservation_id)
        

    