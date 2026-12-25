class Zayavka:
    def __init__(self,id,department,amount):
        self.id = id 
        self.department = department
        self.amount = amount
        self.status = 'pending'
class Budjet:
    def __init__(self,department, count):
        self.count = count
        self.department = department
class Logika:
    def __init__(self, config):
        self.zayavki = []
        self.budjeti = {d:Budjet(d,c) for d,c in config["budgets"].items()}
    def sozdat(self, zayavka):
        if any(z.id == zayavka.id for z in self.zayavki):
            return 'duplicate_id'   
        if self.budjeti.get(zayavka.department) is None:
            return 'unknown_department'
        if zayavka.amount < 1:
            return 'invalid_amount'       
        self.zayavki.append(zayavka)
        return zayavka.id , zayavka.status
    def solgasovat(self, zayavka_id):
        for z in self.zayavki:
            if z.id == zayavka_id:
                if z.status != 'pending':
                    return 'not_pending'
                department = self.budjeti.get(z.department) 
                if department is None:
                    return 'unknown_department'   
                if z.amount > department.count:
                    return 'insufficient_budget'
                z.status = "approved"
                department.count -= z.amount
                return z.status
        return 'unknown_id'
    def otklonit(self,zayavka_id):
        for z in self.zayavki:
            if z.id == zayavka_id:
                if z.status != 'pending':
                    return 'not_pending'
                department = self.budjeti.get(z.department) 
                if department is None:
                    return 'unknown_department'   
                z.status = "rejected"
                return z.status
        return 'unknown_id'
    def sostoyanie(self):
        return self.budjeti, self.zayavki