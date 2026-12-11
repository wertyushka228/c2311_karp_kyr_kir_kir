from asyncio import wait
from turtledemo.round_dance import stop

print("Я ВАЙБКОДЕР!!! Я ВАЙБКОДЕР!!!")
import random


brands_of_car = {
    "BMW": {"fuel":100, "strength":100, "consumption":6},
    "Lada": {"fuel":50, "strength":40, "consumption":10},
    "Volvo": {"fuel":120, "strength":150, "consumption":8},
    "Ferrari": {"fuel":80, "strength":120, "consumption":14}
}

job_list = {
    "Vibecoder (Java developer)":{"salary": 50, "gladness_less":3},
    "Vibecoder (Python developer)":{"salary": 35, "gladness_less":1},
    "Vibecoder (C++ developer)":{"salary": 70, "gladness_less":6},
    "Vibecoder (Assembler developer)":{"salary": 5, "gladness_less":30}
}


class Human:
    def __init__(self, name="Human", job = None, home = None, car = None):
        self.name = name
        self.money = 100
        self.gladness = 50
        self.satiety = 50
        self.job = job
        self.home =  home
        self.car = car

    def get_home(self):
        self.home = House()

    def get_car(self):
        self.car = Auto(brands_of_car)

    def get_job(self):
        if self.car.drive():
            pass
        else:
            self.to_repair()
            return
        self.job = Job(job_list)

    def eat(self):
        if self.home.food <= 0:
            self.shopping("food")
        else:
            if self.satiety >= 100:
                self.satiety = 100
                return
            self.satiety += 5
            self.home.food -= 5

    def work(self):
        if self.car.drive():
            pass
        else:
            if self.car.fuel < 20:
                self.shopping("fuel")
                return
        self.money += self.job.salary
        self.gladness -= self.job.gladness_less
        self.satiety -= 4

    def shopping(self, manage):
        if self.car.drive():
            pass
        else:
            if self.car.fuel < 20:
                manage = "fuel"
            else:
                self.to_repair()
                return
            if manage == "fuel":
                print("I bought fuel")
                self.money -= 100
                self.car.fuel += 100
            elif manage == "food":
                print("Bought food")
                self.money -= 50
            elif manage == "delicacies":
                print("Hooray! Delicious!")
                self.gladness += 10
                self.satiety += 2
                self.money -= 15

    def chill(self):
        self.gladness += 10
        self.home.mess += 5

    def clean_home(self):
        self.gladness -= 5
        self.home.mess = 0

    def to_repair(self):
        self.car.strength += 100
        self.money -= 50

    def days_indexes(self, day):
        m = f"Today the {day} of {self.name}'s life"
        print(f"{m:=^50}", "\n")
        human_indexes = self.name + "'s indexes"
        print(f"{human_indexes:-^50}", "\n")
        print(f"Money - {self.money}")
        print(f"Satiety - {self.satiety}")
        print(f"Gladness - {self.gladness}")
        home_ind = "Home indexes"
        print(f"{home_ind:_^50}", "\n")
        print(f"Food = {self.home.food}")
        print(f"Mess - {self.home.mess}")
        car_ind = f"{self.car.brand} car indexes"
        print(f"{car_ind:#^50}", "\n")
        print(f"Fuel - {self.car.fuel}")
        print(f"Strength - {self.car.strength}")
        

    def is_alive(self):
        if self.gladness < 0:
            print("Depression")
            return False
        if self.satiety < 0:
            print("Dead")
            return False
        if self.money < -500:
            print("Bankrupt")
            return False
        return True

    def live(self, day):
        if self.is_alive() == False:
            return False
        if self.home is None:
            print("Settled in the house")
            self.get_home()
        if self.car is None:
            self.get_car()
            print(f"I bought a car {self.car.brand}")
        if self.job is None:
            self.get_job()
            print(f"I get a job {self.job.job} with salary {self.job.salary}")
        self.days_indexes(day)
        dice = random.randint(1, 4)
        if self.satiety < 20:
            print("Ill go eat")
            self.eat()
        elif self.gladness < 20:
            if self.home.mess > 15:
                print("I will clean the house")
                self.clean_home()
            else:
                print("Lets chill!")
                self.chill()
        elif self.money < 0:
            print("Start working!")
            self.work()
        elif self.car.strength < 15:
            print("I need to repair my car")
            self.to_repair()
        elif dice == 1:
            print("Lets chill")
            self.chill()
        elif dice == 2:
            print("Start working!")
            self.work()
        elif dice == 3:
            print("Cleaning time")
            self.clean_home()
        elif dice == 4:
            print("Time to treats!")
            self.shopping("delicacies")


class Cat():
    def __init__(self, Home = None):
        self.name = "Barsik"
        self.age = 6
        self.mischief = 0.2
        self.satiety = 50
        self.gladness = 50
        self.punishment_choice = 0
        self.alive = True

    def cat_eat(self):
        if self.home.food >= 3:
            self.satiety += 3
            self.home.food -= 3
        else:
            print("No food!")

    def game(self):
        self.mischief += 0.1
        self.satiety -= 1
        self.gladness += 7
        self.home.mess += 2
        self.punishment_choice += 0.3
        if self.punishment_choice >= 3:
            self.punishment()


    def punishment(self):
        self.punishment_choice = 0
        self.gladness -= 3
        self.mischief -= 0.15

    def is_alive_cat(self):
        if self.gladness < 0:
            print("Depression")
            return False
        if self.satiety < 0:
            print("Dead")
            return False
        return True

    def live_cat(self, day):
        self.days_cat_indexes(day)
        dice_cat = 3

        if self.satiety < 20:
            print("Ill go eat")
            self.cat_eat()

        elif self.gladness < 20:
            self.game(self)
        elif dice_cat == 1:
            print("Lets game")
            self.game(self)
        elif dice_cat == 2:
            print("Start eat!")
            self.cat_eat()
        else:
            self.meow()

        self.days_cat_indexes(day)

    def days_cat_indexes(self, day):
        c = f"Today the {day} of {self.name}'s life"
        print(f"{c:=^50}", "\n")
        days_cat_indexes = self.name + "'s indexes"
        print(f"{days_cat_indexes:-^50}", "\n")
        print(f"Satiety - {self.satiety}")
        print(f"Gladness - {self.gladness}")

    def meow(self):
        print("Meow! Meow!")
        print("You are a nice cat!")
        self.gladness += 5
        self.punishment_choice -= 0.3

class Auto:
    def __init__(self, brand_list):
        self.brand = random.choice(list(brand_list))
        self.fuel = brand_list[self.brand]["fuel"]
        self.strength = brand_list[self.brand]["strength"]
        self.consumption = brand_list[self.brand]["consumption"]

    def drive(self):
        if self.strength > 0 and self.fuel > self.consumption:
            self.fuel -= self.consumption
            self.strength -= 1
            return True
        else:
            print("The car cannot move")
            return False

class House:
    def __init__(self):
        self.mess = 0
        self.food = 0


class Job:
    def __init__(self, job_list):
        self.job = random.choice(list(job_list))
        self.salary = job_list[self.job]["salary"]
        self.gladness_less = job_list[self.job]["gladness_less"]


hum1 = Human(name="WERTYUshka")
cat1 = Cat()
hum1.get_home()
hum1.home.food = 50
cat1.home = hum1.home

for day in range(1, 8):
    if hum1.live(day) == False:
        break

for day_cat in range(1, 8):
    if cat1.live_cat(day_cat) == False:
        break