from storage import read_file,save_file
class Ledger:
    def __init__(self):
        self.amounts = read_file()

    def add(self,amount,note):
        self.amounts.append({"amount":amount,"note":note})
        save_file(self.amounts)

    def list_all(self):
        for i in range(len(self.amounts)):
            print(f"{i+1}. {self.amounts[i]['amount']} {self.amounts[i]['note']}")

    def total(self):
        return sum(x["amount"] for x in self.amounts)