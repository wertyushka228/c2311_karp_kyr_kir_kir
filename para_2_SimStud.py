import random

class Student:
    def __init__(self, name):
        self.name = name
        self.gladness = 50
        self.money = 10000
        self.progress = 0
        self.alive = True

    def to_study(self):
        print("Time to study")
        self.progress += 0.12
        self.gladness -= 5
        self.money -= 3000

    def to_work(self):
        print("Go working")
        self.gladness -= 3
        self.money += 50000

    def to_sleep(self):
        print("I will sleep")
        self.gladness += 3

    def to_chill(self):
        print("Rest time")
        self.gladness += 5
        self.progress -= 0.1
        self.money -= 20000

    def is_alive(self):
        if self.progress < -0.5:
            print("Cast out...")
            self.alive = False
        elif self.gladness < 0:
            print("Depression")
            self.alive = False
        elif self.progress > 5:
            print("Passed externally")
            self.alive = False
        elif self.money > 2999999:
            print("Really business man")
            self.alive = False

    def end_of_day(self):
        print(f"Gladness = {self.gladness}")
        print(f"Progress = {self.progress}")
        print(f"Money = {self.money}")

    def live(self, day):
        if self.money < 10000:
            print("I will work")
            self.to_work()

        if self.progress < 0:
            print("I will study")
            self.to_study()

        if self.gladness < 5:
            print("I will rest")
            self.to_chill()

        mess = f"Day {day} of {self.name} life"
        print(f"{mess:=^50}")
        live_cube = random.randint(1, 4)
        if live_cube == 1:
            self.to_study()
        elif live_cube == 2:
            self.to_sleep()
        elif live_cube == 3:
            self.to_chill()
        elif live_cube == 4:
            self.to_work()
        self.end_of_day()
        self.is_alive()




first_stud = Student(name="WERTYUshka")
second_stud = Student(name="WERTYU")

for day in range(365):
    if first_stud.alive:
        first_stud.live(day)
    if second_stud.alive:
        second_stud.live(day)












