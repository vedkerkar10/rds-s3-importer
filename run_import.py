
import configparser
from importers.factory import ImporterFactory
from utils.aws_secrets import get_secret

def main():
    config = configparser.ConfigParser()
    config.read("config.ini")

    import_type = input("Enter import type (S3/RDS): ").strip()

    if import_type.upper() == "RDS":
        secret_name = config["AWS"]["secret_name"]
        region = config["AWS"]["region"]
        db_config = get_secret(secret_name, region) # username,password,host,port
        db_config["driver"] = config["DB"]["driver"]
        db_config["table_name"] = config["DB"]["table_name"]
        db_config["database"] = config["DB"].get("database", "test")
        db_config["engine"] = config["DB"].get("dialect","mysql")
        importer = ImporterFactory.get_importer("RDS", db_config)
        importer.import_data() 

    elif import_type.upper() == "S3":
        s3_config = config["S3"]
        region = config["AWS"]["region"]
        importer = ImporterFactory.get_importer("S3", {**s3_config, "region": region})
        file_path = input("Enter local file path to upload: ").strip()
        importer.import_data(file_path)

    else:
        print("Invalid import type. Choose S3 or RDS.")

if __name__ == "__main__":
    main()
