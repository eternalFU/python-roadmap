from ledger import Ledger

def main():
    filename = "data.json"
    l = Ledger()
    while True:
        print("1 记一笔 / 2 查看 / 3 总计 / 4 退出")
        try:
            choice = int(input("选择:"))
        except ValueError:
            print("输入的不是整数")
        else:
            if choice == 1:
                try:
                    l.add(float(input("金额:")),input("备注:"))
                except ValueError:
                    print("金额必须是数字")
            elif choice == 2:
                l.list_all()
            elif choice == 3:
                print(l.total())
            elif choice == 4:
                break
            else:
                print("无效选项")

if __name__ == "__main__":
    main()

#运行结果
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:abc
# 输入的不是整数
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:5
# 无效选项
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:1
# 金额:abc
# 金额必须是数字
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:1
# 金额:-35.5
# 备注:午饭
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:1
# 金额:-16.5
# 备注:晚饭
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:1
# 金额:100
# 备注:工资
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:2
# 1. -35.5 午饭
# 2. -16.5 晚饭
# 3. 100.0 工资
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:3
# 48.0
# 1 记一笔 / 2 查看 / 3 总计 / 4 退出
# 选择:4
# ["{'amount': -35.5, 'note': '午饭'}\n", "{'amount': -16.5, 'note': '晚饭'}\n", "{'amount': 100.0, 'note': '工资'}\n"]
