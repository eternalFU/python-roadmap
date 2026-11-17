text = "the cat and the dog and the bird"
dic = {}
for word in text.split():
    dic[word] = dic.get(word,0)+1
print(dic)