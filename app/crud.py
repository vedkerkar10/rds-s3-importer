from typing import List, Optional, Iterable
from importers.rds_handler import RDSTableHandler, Employee
from sqlalchemy.orm import Session
from sqlalchemy import select
import csv
import io

class CRUD:
    def __init__(self, db_config):

        self.handler = RDSTableHandler(db_config)
        self.Session = self.handler.Session

    def list_items(self, limit: int = 100, offset: int = 0) -> List[Employee]:
        session: Session = self.Session()
        try:
            stmt = select(Employee).order_by(Employee.id).limit(limit).offset(offset)
            result = session.execute(stmt).scalars().all()
            return result
        finally:
            session.close()

    def get_item(self, item_id: int) -> Optional[Employee]:
        session: Session = self.Session()
        try:
            return session.get(Employee, item_id)
        finally:
            session.close()

    def create_item(self, name: str, salary: float, salary_date) -> Employee:
        session: Session = self.Session()
        try:
            emp = Employee(name=name, salary=salary, salary_date=salary_date)
            session.add(emp)
            session.commit()
            session.refresh(emp)
            return emp
        finally:
            session.close()

    def update_item(self, item_id: int, name: str, salary: float, salary_date) -> Optional[Employee]:
        session: Session = self.Session()
        try:
            emp = session.get(Employee, item_id)
            if not emp:
                return None
            emp.name = name
            emp.salary = salary
            emp.salary_date = salary_date
            session.commit()
            session.refresh(emp)
            return emp
        finally:
            session.close()

    def delete_item(self, item_id: int) -> bool:
        session: Session = self.Session()
        try:
            emp = session.get(Employee, item_id)
            if not emp:
                return False
            session.delete(emp)
            session.commit()
            return True
        finally:
            session.close()

    def count(self) -> int:
        session: Session = self.Session()
        try:
            return session.query(Employee).count()
        finally:
            session.close()

