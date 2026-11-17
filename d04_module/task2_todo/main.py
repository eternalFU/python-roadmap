from todo import TodoList

def main():
    t = TodoList()
    print("1 添加 / 2 完成 / 3 查看 / 4 退出")
    while True:
        try:
            choice = int(input("请选择:"))
        except ValueError:
            print("输入不合法")
        else:
            if choice == 1:
                t.add(input("任务:"))
            elif choice == 2:
                try:
                    t.done(int(input("第几条:"))-1)
                except ValueError:
                    print("输入的不是数字")
                except IndexError:
                    print("输入的数字不合理")
            elif choice == 3:
                for task in t.list_all():
                    print(task)
            elif choice == 4:
                break
            else:
                print("无效选项")

if __name__ == "__main__":
    main()

#运行结果
# 1 添加 / 2 完成 / 3 查看 / 4 退出
# 请选择:1
# 任务:洗菜
# 请选择:1
# 任务:写作业
# 请选择:1
# 任务:跑步
# 请选择:2
# 第几条:2
# 请选择:3
# [ ] 洗菜
# [x] 写作业
# [ ] 跑步
# 请选择:4
