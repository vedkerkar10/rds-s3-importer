from .rds_handler import RDSTableHandler
from abc import ABC, abstractmethod

class DataImporter(ABC):
    @abstractmethod
    def import_data(self):
        pass

class RDSImporter(DataImporter):
    def __init__(self, db_config):
        self.handler = RDSTableHandler(db_config)

    def import_data(self):
        if self.handler.is_table_empty():
            print("RDS: Table empty. Inserting sample records...")
            self.handler.insert_sample_records(10000)
            print("RDS: Inserted 10,000 sample records.")
        else:
            print("RDS: Table already has data")
