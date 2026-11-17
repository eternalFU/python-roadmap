class TodoList:
    def __init__(self):
        self.tasks = []

    def add(self,task):
        self.tasks.append({"task":task,"done":False})

    def done(self,index):
        self.tasks[index]["done"] = True

    def list_all(self):
        result = []
        for task in self.tasks:
            mark = "[x]" if task["done"] else "[ ]"
            result.append(f'{mark} {task["task"]}')
        return result

    def __len__(self):
        return len(self.tasks)

    def __str__(self):
        done_nums = sum(n["done"] for n in self.tasks)
        return f"TodoList({len(self.tasks)} tasks,{done_nums} done)"

t = TodoList()
t.add("买菜")
t.add("写作业")
t.add("跑步")
t.done(1)
print(t.list_all())
print(t)