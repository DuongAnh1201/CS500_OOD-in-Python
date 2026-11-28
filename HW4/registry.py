from expedition import ExpeditionWindow
from gears import Gear, GearRequest
from interface import BaseRegistry, GearRequestStatus, Repository
from repository import CustomerRepository, GuideRepository, InventoryRepository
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
        gear.condition_ratings = rating 
        self.update(gear)

    def set_available(self, gear_id: str, avail: bool) -> None:
        gear = self.get_by_id(gear_id)
        gear.set_available(avail)
        self.update(gear)

    def add_maintenance_record(self, gear_id, record: str) -> None:
        gear = self.get_by_id(gear_id)
        gear.add_maintenance_record(record)
        self.update(gear)

    def get_maintenance_record(self, gear_id) -> str:
        gear = self.get_by_id(gear_id)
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
        guide.add_technical_skill(skill, level)
        self.update(guide)

    def remove_skill(self, guide_id: str, skill: str) -> None:
        guide = self.get_by_id(guide_id)
        guide.remove_technical_skill(skill)
        self.update(guide)

    def add_availability(self, guide_id: str, dates: list[str]) -> None:
        guide = self.get_by_id(guide_id)
        for date in dates:
            guide.add_availability(date)
        self.update(guide)
        
    def remove_availability(self, guide_id, dates: list[str]) -> None:
        guide = self.get_by_id(guide_id)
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

    