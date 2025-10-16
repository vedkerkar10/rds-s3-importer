import boto3
from .rds_importer import DataImporter
from pathlib import Path

class S3Importer(DataImporter):
    def __init__(self, bucket_name, folder, region):
        self.s3 = boto3.client("s3", region_name=region)
        self.bucket_name = bucket_name
        self.folder = folder.strip("/")

    def import_data(self, file_path):
        file_path = Path(file_path)
        key = f"{self.folder}/{file_path.name}" if self.folder else file_path.name
        self.s3.upload_file(str(file_path), self.bucket_name, key)
        print(f"S3: Uploaded {file_path} to s3://{self.bucket_name}/{key}")
