from .rds_importer import RDSImporter
from .s3_importer import S3Importer

class ImporterFactory:
    @staticmethod
    def get_importer(import_type, config):
        if import_type.upper() == "RDS":
            return RDSImporter(config)
        elif import_type.upper() == "S3":
            return S3Importer(config["bucket"], config.get("folder",""), config["region"])
        else:
            raise ValueError("Invalid import")
