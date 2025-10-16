from generator.data_generator import DataGenerator

if __name__ == "__main__":
    rows = 1000000
    workers = 10
    seed = 123

    gen = DataGenerator(out_dir="data", prefix="employees")
    csv_path = gen.generate(rows=rows, workers=workers, seed=seed)
    parquet_path = gen.csv_to_parquet(csv_path)

    print(f"CSV generated at: {csv_path}")
    print(f"Parquet generated at: {parquet_path}")
