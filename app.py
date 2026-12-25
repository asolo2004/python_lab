import json
import os

from fastapi import Body, FastAPI, HTTPException

from business_logika import Logika, Zayavka

config_path = os.environ.get("APP_CONFIG")
if config_path is None:
    config_path = os.path.join(os.path.dirname(__file__), 'examples','config.json')
with open(config_path) as f:
    l = Logika(json.load(f))


app = FastAPI()

#GET /state
#Вернуть остатки бюджетов всех отделов и статусы всех заявок. {"remaining": {"sales":3000},"statuses":{"e1":"approved"}}
@app.get("/state")
def status():
    return {
        "remaining": {b.department: b.count for name, b in l.sostoyanie()[0].items()},
        "statuses": {z.id: z.status for z in l.sostoyanie()[1]},
    }  


#POST /expense-requests c {"id":"e1","department":"sales", "amount":7000}
#Создать заявку. Бюджет сохраняется. Вернуть 201 и {"id":"e1","status":"pending"}
@app.post("/expense-requests", status_code=201)
def create_expense_request(
    id: str = Body(..., pattern=r"^[A-Za-z0-9_-]+$"),
    department: str = Body(...),
    amount: int = Body(...),
):
    result = l.sozdat(Zayavka(id, department, amount))
    if isinstance(result, tuple):
        zid, st = result
        return {"id": zid, "status": st}
    if result == "duplicate_id":
        raise HTTPException(status_code=409, detail="duplicate_id")
    if result == "unknown_department":
        raise HTTPException(status_code=404, detail="unknown_department")
    if result == "invalid_amount":
        raise HTTPException(status_code=422, detail="invalid_amount")
    raise HTTPException(status_code=500, detail=result)

#PATCH /expense-requests/e1 c {"status":"approved"}
#Согласовать заявку и списать сумму из бюджета отдела. Вернуть 200 и {"id":"e1","status":"approved"}

#PATCH /expense-requests/e1 c {"status":"rejected"}
#Отклонить заявку. Бюджет сохраняется. Вернуть 200 и {"id":"e1","status":"rejected"}
@app.patch("/expense-requests/{request_id}")
def update_expense_request(
    request_id: str,
    status: str = Body(..., embed=True, pattern="^(approved|rejected)$"),
):
    if status == "approved":
        result = l.solgasovat(request_id)
    else:
        result = l.otklonit(request_id)

    if result == "unknown_id":
        raise HTTPException(status_code=404, detail="unknown_id")
    if result == "not_pending":
        raise HTTPException(status_code=409, detail="not_pending")
    if result == "insufficient_budget":
        raise HTTPException(status_code=409, detail="insufficient_budget")

    return {"id": request_id, "status": result}