from business_logika import Logika, Zayavka


#POST /expense-requests с
#{"id":"e1","department":"sales","amount":7000}
#{"id":"e2","department":"sales","amount":4000}
def test_kontrolny_stsenariy():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 7000))
    assert l.sozdat(Zayavka("e2", "sales", 4000)) == ("e2", "pending")
    l.solgasovat("e1")
    l.solgasovat("e2")
    l.otklonit("e2")
    l.sozdat(Zayavka("e3", "sales", 3000))
    l.solgasovat("e3")
    assert l.sostoyanie()[0]["sales"].count == 0



#POST /expense-requests с
#{"id":"e1","department":"sales","amount":100} — дважды
def test_sozdat_duplicate_id():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "sales", 100)) == ("e1", "pending")
    assert l.sozdat(Zayavka("e1", "sales", 100)) == "duplicate_id"


#POST /expense-requests с
#{"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"rejected"}
#{"id":"e1","department":"sales","amount":100} — снова
def test_sozdat_duplicate_id_derzhitsya_posle_otkloneniia():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.otklonit("e1")
    assert l.sozdat(Zayavka("e1", "sales", 100)) == "duplicate_id"


#POST /expense-requests с
#{"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"approved"}
#POST /expense-requests с
#{"id":"e1","department":"sales","amount":100} — снова
def test_sozdat_duplicate_id_derzhitsya_posle_odobreniia():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.solgasovat("e1")
    assert l.sozdat(Zayavka("e1", "sales", 100)) == "duplicate_id"


#POST /expense-requests с
#{"id":"e1","department":"hr","amount":100}

def test_sozdat_unknown_department():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "hr", 100)) == "unknown_department"


#POST /expense-requests с
#{"id":"e1","department":"sales","amount":0}

def test_sozdat_invalid_amount_zero():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "sales", 0)) == "invalid_amount"


#POST /expense-requests с
#{"id":"e1","department":"sales","amount":-500}

def test_sozdat_invalid_amount_negative():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "sales", -500)) == "invalid_amount"


#POST /expense-requests с
#{"id":"e1","department":"sales","amount":1}

def test_sozdat_amount_granica_odin_ok():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "sales", 1)) == ("e1", "pending")


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#POST /expense-requests с {"id":"e1","department":"hr","amount":100}
def test_sozdat_prioritet_duplicate_nad_unknown_department():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    assert l.sozdat(Zayavka("e1", "hr", 100)) == "duplicate_id"


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#POST /expense-requests с {"id":"e1","department":"sales","amount":0}

def test_sozdat_prioritet_duplicate_nad_invalid_amount():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    assert l.sozdat(Zayavka("e1", "sales", 0)) == "duplicate_id"


#POST /expense-requests с
#{"id":"e1","department":"hr","amount":0}

def test_sozdat_prioritet_unknown_department_nad_invalid_amount():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "hr", 0)) == "unknown_department"



#POST /expense-requests с {"id":"e1","department":"hr","amount":100} — unknown_department
#POST /expense-requests с {"id":"e2","department":"sales","amount":0} — invalid_amount

def test_sozdat_otkaz_ne_meniaet_sostoyanie():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "hr", 100))
    l.sozdat(Zayavka("e2", "sales", 0))
    budjeti, zayavki = l.sostoyanie()
    assert budjeti["sales"].count == 10000
    assert zayavki == []


#POST /expense-requests с {"id":"e1","department":"hr","amount":100} — unknown_department
#POST /expense-requests с {"id":"e1","department":"sales","amount":100} — повторно с тем же ID
def test_sozdat_otkaz_ne_zanimayet_id():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.sozdat(Zayavka("e1", "hr", 100)) == "unknown_department"
    assert l.sozdat(Zayavka("e1", "sales", 100)) == ("e1", "pending")



#PATCH /expense-requests/nope с {"status":"approved"}

def test_solgasovat_unknown_id():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.solgasovat("nope") == "unknown_id"


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"approved"}
#PATCH /expense-requests/e1 с {"status":"approved"} — снова

def test_solgasovat_not_pending_approved():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.solgasovat("e1")
    assert l.solgasovat("e1") == "not_pending"


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"rejected"}
#PATCH /expense-requests/e1 с {"status":"approved"}

def test_solgasovat_not_pending_rejected():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.otklonit("e1")
    assert l.solgasovat("e1") == "not_pending"


#POST /expense-requests с {"id":"e1","department":"sales","amount":500}
#PATCH /expense-requests/e1 с {"status":"approved"}


def test_solgasovat_insufficient_budget():
    l = Logika({"budgets": {"sales": 100}})
    l.sozdat(Zayavka("e1", "sales", 500))
    assert l.solgasovat("e1") == "insufficient_budget"


#POST /expense-requests с {"id":"e1","department":"sales","amount":500}
#PATCH /expense-requests/e1 с {"status":"approved"}
#GET /state
#Бюджет sales = 100

def test_solgasovat_insufficient_budget_ostavliaet_pending_i_budjet():
    l = Logika({"budgets": {"sales": 100}})
    l.sozdat(Zayavka("e1", "sales", 500))
    l.solgasovat("e1")
    budjeti, zayavki = l.sostoyanie()
    assert budjeti["sales"].count == 100
    assert zayavki[0].status == "pending"


#POST /expense-requests с {"id":"e1","department":"sales","amount":1000}
#PATCH /expense-requests/e1 с {"status":"approved"}
#Бюджет sales = 1000

def test_solgasovat_tochno_do_budjeta():
    l = Logika({"budgets": {"sales": 1000}})
    l.sozdat(Zayavka("e1", "sales", 1000))
    assert l.solgasovat("e1") == "approved"
    assert l.sostoyanie()[0]["sales"].count == 0



#PATCH /expense-requests/nope с {"status":"rejected"}
def test_otklonit_unknown_id():
    l = Logika({"budgets": {"sales": 10000}})
    assert l.otklonit("nope") == "unknown_id"


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"approved"}
#PATCH /expense-requests/e1 с {"status":"rejected"}
def test_otklonit_not_pending_approved():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.solgasovat("e1")
    assert l.otklonit("e1") == "not_pending"


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"rejected"}
#PATCH /expense-requests/e1 с {"status":"rejected"} — снова

def test_otklonit_not_pending_rejected():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.otklonit("e1")
    assert l.otklonit("e1") == "not_pending"


#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#PATCH /expense-requests/e1 с {"status":"rejected"}
#GET /state
#Бюджет sales = 1000

def test_otklonit_ne_trogaet_budjet():
    l = Logika({"budgets": {"sales": 1000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.otklonit("e1")
    assert l.sostoyanie()[0]["sales"].count == 1000




#POST /expense-requests с {"id":"e1","department":"sales","amount":1000}
#PATCH /expense-requests/e1 с {"status":"approved"}
#GET /state
#Бюджеты: sales = 1000, hr = 500
def test_neskolko_otdelov_izolirovany():
    l = Logika({"budgets": {"sales": 1000, "hr": 500}})
    l.sozdat(Zayavka("e1", "sales", 1000))
    l.solgasovat("e1")
    budjeti, _ = l.sostoyanie()
    assert budjeti["sales"].count == 0
    assert budjeti["hr"].count == 500




#POST /expense-requests с {"id":"e1","department":"sales","amount":100}
#POST /expense-requests с {"id":"e2","department":"sales","amount":200}
#PATCH /expense-requests/e1 с {"status":"approved"}
#PATCH /expense-requests/e2 с {"status":"rejected"}
#GET /state
#Бюджет sales = 10000
def test_sostoyanie_forma():
    l = Logika({"budgets": {"sales": 10000}})
    l.sozdat(Zayavka("e1", "sales", 100))
    l.sozdat(Zayavka("e2", "sales", 200))
    l.solgasovat("e1")
    l.otklonit("e2")
    budjeti, zayavki = l.sostoyanie()
    assert budjeti["sales"].count == 9900
    assert {z.id: z.status for z in zayavki} == {
        "e1": "approved",
        "e2": "rejected",
    }