from counter import WordCounter

def main():
    w = WordCounter()
    filename = "word.txt"
    print(w.nums(filename))

if __name__ == "__main__":
    main()

#运行结果
#[('apple', 5), ('banana', 3), ('cat', 2)]
