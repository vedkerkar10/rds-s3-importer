import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
import multiprocessing as mp
import uuid
import os

from faker import Faker
import pandas as pd
import logging
import time

logger = logging.getLogger("DataGenerator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def _worker_write_chunk(args):
    start_id, end_id, temp_path, seed = args
    faker = Faker()
    if seed is not None:
        Faker.seed(seed + start_id)
        random.seed(seed + start_id)

    Path(temp_path).parent.mkdir(parents=True, exist_ok=True)
    with open(temp_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        for empid in range(start_id, end_id + 1):
            name = faker.name()
            salary = round(random.uniform(25000, 200000), 2)
            salary_date = (datetime.now() - timedelta(days=random.randint(0, 365*5))).strftime("%Y-%m-%d")
            writer.writerow([empid, name, salary, salary_date])
    return temp_path

class DataGenerator:
    def __init__(self, out_dir: str = "data", prefix: str = "employees"):
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.prefix = prefix
        self.HEADER = ["empid","name","salary","salary_date"]

    def generate(self, rows: int=1000000, workers: int=None, seed: int=None) -> Path:
        start_time = time.time()
        if rows <= 0:
            raise ValueError("rows must be > 0")

        workers = mp.cpu_count() - 2 if workers is None else workers
        workers = min(workers, rows)

        base, rem = divmod(rows, workers)
        ranges = []
        start = 1
        for i in range(workers):
            size = base + (1 if i < rem else 0)
            end = start + size - 1
            ranges.append((start,end))
            start = end + 1

        unique_id = uuid.uuid4().hex[:8]
        tasks = [(s,e,str(self.out_dir/f"{self.prefix}_chunk_{unique_id}_{i}.csv"), seed or 0) for i,(s,e) in enumerate(ranges)]

        logger.info("Generating CSV in parallel: %d rows, %d workers", rows, workers)
        with mp.Pool(processes=workers) as pool:
            parts = pool.map(_worker_write_chunk, tasks)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        final_csv = self.out_dir / f"{self.prefix}_{timestamp}.csv"
        logger.info("Concatenating chunks to final CSV: %s", final_csv)
        with final_csv.open("w", newline="", encoding="utf-8") as outfh:
            writer = csv.writer(outfh)
            writer.writerow(self.HEADER)
            for part in parts:
                with open(part,"r",encoding="utf-8") as fh:
                    for line in fh:
                        outfh.write(line)

        # remove chunks
        for part in parts:
            try: 
                os.remove(part)
            except OSError: 
                pass

        elapsed = time.time() - start_time
        logger.info("CSV generation complete in %.2f seconds", elapsed)
        return final_csv

    def csv_to_parquet(self, csv_path: str, parquet_path: str = None) -> Path:
        csv_path = Path(csv_path)
        parquet_path = parquet_path or self.out_dir / f"{csv_path.stem}.parquet"
        logger.info("Converting CSV to Parquet: %s -> %s", csv_path, parquet_path)
        df = pd.read_csv(csv_path)
        df.to_parquet(parquet_path, engine="pyarrow", index=False)
        return parquet_path
