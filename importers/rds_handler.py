from sqlalchemy import create_engine, Column, Integer, String, Float, Date
from sqlalchemy.orm import sessionmaker, declarative_base
import random
from faker import Faker
import logging

logger = logging.getLogger("RDSTableHandler")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


Base = declarative_base()

class Employee(Base):
    __tablename__ = "emp_ved"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    salary = Column(Float)
    salary_date = Column(Date)

class RDSTableHandler:
    def __init__(self, db_config):
        self.database_url = (
            f"{db_config['engine']}+{db_config.get('driver','pymysql')}://"
            f"{db_config['username']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}/{db_config['database']}"
        )
        logger.info("[RDSTableHandler] Connecting to DB: %s" ,self.database_url)
        self.engine = create_engine(self.database_url)
        self.Session = sessionmaker(bind=self.engine)
        Base.metadata.create_all(self.engine)


    def is_table_empty(self):
        session = self.Session()
        count = session.query(Employee).count()
        session.close()
        return count == 0

    def insert_sample_records(self, n=10000):
        session = self.Session()
        fake = Faker()
        employees = [
            Employee(name=fake.name(),
                     salary=round(random.uniform(30000,150000),2),
                     salary_date=fake.date_between(start_date='-1y',end_date='today')
                     )
            for _ in range(n)
        ]
        session.bulk_save_objects(employees)
        session.commit()
        session.close()
