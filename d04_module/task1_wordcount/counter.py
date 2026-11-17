from io_utils import read_file
class WordCounter:
    def __init__(self):
        self.counts = {}

    def nums(self,filename,n=3):
        content = read_file(filename)
        for word in content.split():
            self.counts[word] = self.counts.get(word,0)+1
        return sorted(self.counts.items(),key = lambda x:x[1],reverse=True)[:n]