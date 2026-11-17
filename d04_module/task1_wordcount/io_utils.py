def read_file(filename):
    try:
        with open(filename,encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
         print("文件不存在")
         return None