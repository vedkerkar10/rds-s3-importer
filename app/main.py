from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
import configparser
from utils.aws_secrets import get_secret
from app.schemas import EmployeeSchema
from app.crud import CRUD
from typing import List

cfg = configparser.ConfigParser()
cfg.read("config.ini")
secret_name = cfg["AWS"]["secret_name"]
region = cfg["AWS"]["region"]

secret = get_secret(secret_name, region)

db_config = dict(secret)  # username,password,host,port
db_config["dialect"] = cfg["DB"].get("dialect", "mysql")
db_config["driver"] = cfg["DB"].get("driver", "pymysql")
db_config["database"] = secret.get("database") or cfg["DB"].get("database", "test")
db_config["table_name"] = cfg["DB"].get("table_name", "emp_ved")

crud = CRUD(db_config)
app = FastAPI(title="Employee CRUD")

DEFAULT_LIMIT = 100
MAX_LIMIT = 10000   

@app.get("/items", response_model=List[EmployeeSchema])
def get_items(limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT), offset: int = Query(0, ge=0)):
    items = crud.list_items(limit=limit, offset=offset)
    return items

@app.get("/items/count")
def get_count():
    total = crud.count()
    return {"count": total}

@app.get("/items/{item_id}", response_model=EmployeeSchema)
def get_item(item_id: int): 
    emp = crud.get_item(item_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp

@app.post("/items", response_model=EmployeeSchema)
def create_item(item: EmployeeSchema):
    created = crud.create_item(name=item.name, salary=item.salary, salary_date=item.salary_date)
    return created

@app.put("/items/{item_id}", response_model=EmployeeSchema)
def update_item(item_id: int, item: EmployeeSchema):
    updated = crud.update_item(item_id, name=item.name, salary=item.salary, salary_date=item.salary_date)
    if not updated:
        raise HTTPException(status_code=404, detail="Employee not found")
    return updated

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    ok = crud.delete_item(item_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"deleted": ok}