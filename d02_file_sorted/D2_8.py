filename = "word.txt"
try:
    with open(filename, encoding="utf-8") as f:
        content = f.read()
except FileNotFoundError:
    print("未找到文件")
else:
    dic = {}
    for word in content.split():
        dic[word] = dic.get(word,0)+1
    result = sorted(dic.items(),key = lambda x:x[1],reverse=True)[:3]
    print(result)