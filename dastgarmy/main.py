import json
class App:

    def __init__(self):
        self.var = 12345
        self.string = "hello world"
        self.list1 = [1,2,3,4]
        self.list2 = [1,2,3,4,5,7,8]
        
    def run(self):
        print(list(zip(self.list1,self.list2)))

if __name__ == "__main__":
    app = App()
    app.run()