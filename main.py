import pygame as pg
import time
import json
import random

pg.init()

icon = pg.image.load("images/health.png")
pg.display.set_icon(icon)

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550

ICON_SIZE = 80

DOG_WIDTH = 310
DOG_HEIGHT = 500

BUTTON_WIDTH = 200
BUTTIN_HEIGHT = 60

FOOD_SIZE = 200
TOY_SIZE = 100

GRID = 10

FPS = 60

font = pg.font.Font(None, 40)
font_mini = pg.font.Font(None, 15)
font_maxi = pg.font.Font(None, 200)

def load_image(file, width, height):
    image = pg.image.load(file).convert_alpha()
    image = pg.transform.scale(image, (width, height))
    return image


def text_render(text):
    return font.render(str(text), True, "black")


new_game_data = {
    "happiness": 100,
    "satiety": 100,
    "health": 100,
    "money": 0,
    "coins_per_second": 1,
    "clothes": [
        {
            "name": "Синяя футболка",
            "price": 10,
            "image": "images/items/blue t-shirt.png",
            "is_using": False,
            "is_bought": False
        },
        {
            "name": "Ботинки",
            "price": 50,
            "image": "images/items/boots.png",
            "is_using": False,
            "is_bought": False
        },
        {
            "name": "Шляпа",
            "price": 50,
            "image": "images/items/hat.png",
            "is_using": False,
            "is_bought": False
        }
    ]
}

class Toy(pg.sprite.Sprite):
    def __init__(self, image, screen_width):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        
        # Начальная позиция - случайная позиция сверху за пределами экрана
        self.rect.x = random.randint(0, screen_width - self.rect.width)
        self.rect.y = -self.rect.height
        
        # Скорость падения (случайная для разнообразия)
        self.speed = random.uniform(2, 5)
        
    def update(self, screen_height):
        # Двигаем игрушку вниз
        self.rect.y += self.speed
        
        floor = screen_height - 120

        if self.rect.top > floor:
            self.kill()

class Dog(pg.sprite.Sprite):
    def __init__(self,):
        pg.sprite.Sprite.__init__(self)

        self.image = load_image("images/dog.png", DOG_WIDTH // 2, DOG_HEIGHT // 2)
        self.rect = self.image.get_rect()

        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.centery = SCREEN_HEIGHT - GRID * 14

    def update(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_a]:
            self.rect.x -= 2
        if keys[pg.K_d]:
            self.rect.x += 2

class MiniGame:
    def __init__(self, game):
        self.game = game
        self.game_background = load_image("images/game_background.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.toy_images = [
            load_image("images/toys/ball.png", TOY_SIZE, TOY_SIZE),
            load_image("images/toys/blue bone.png", TOY_SIZE, TOY_SIZE),
            load_image("images/toys/red bone.png", TOY_SIZE, TOY_SIZE)
        ]

        self.new_game()

    def new_game(self):
        self.toys = pg.sprite.Group()

        self.dog = Dog()

        self.score = 0

        self.start_time = pg.time.get_ticks()
        self.interval = 1000 * 15

        self.spawn_timer = 0
        self.spawn_interval = 60

    def create_falling_toy(self):
        # Создание новой падающей игрушки
        toy_image = random.choice(self.toy_images)
        new_toy = Toy(toy_image, SCREEN_WIDTH)

        if new_toy.rect.right > SCREEN_WIDTH - 97:
            new_toy.rect.right = SCREEN_WIDTH - 97
        if new_toy.rect.left < 97:
            new_toy.rect.left = 97

        self.toys.add(new_toy)
        return new_toy

    def update(self):

        self.dog.update()

        if self.dog.rect.left < 97:
            self.dog.rect.left = 97
        if self.dog.rect.right > SCREEN_WIDTH - 97:
            self.dog.rect.right = SCREEN_WIDTH - 97

        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.create_falling_toy()
            self.spawn_timer = 0
            self.spawn_interval = random.randint(30, 90)
        
        # Обновление падающих игрушек
        self.toys.update(SCREEN_HEIGHT)
        
        # Проверка столкновений собаки с игрушками
        caught_toys = pg.sprite.spritecollide(self.dog, self.toys, True, pg.sprite.collide_rect_ratio(0.6))
        for toy in caught_toys:
            self.score += 1
            self.game.data["money"] += 1
            self.game.data['happiness'] += 1


    def draw(self, screen):
        screen.blit(self.game_background, (0, 0))
        self.toys.draw(screen)

        screen.blit(self.dog.image, self.dog.rect)

        score_text = text_render(self.score)
        screen.blit(score_text, (GRID * 12, GRID * 9))
        

class Food:
    def __init__(self, name, price, file, satiety, medicine_power=0):
        self.name = name
        self.price = price
        self.satiety = satiety
        self.medicine_power = medicine_power
        self.image = load_image(file, FOOD_SIZE, FOOD_SIZE)

class FoodMenu:
    def __init__(self, game):
        self.game = game
        self.menu_page = load_image("images/menu/menu_page.png", SCREEN_WIDTH, SCREEN_HEIGHT)


        self.items = [Food("Мясо", 30, "images/food/meat.png", 10),
                      Food("Корм", 40, "images/food/dog food.png", 15),
                      Food("Элитный корм", 100, "images/food/dog food elite.png", 25, medicine_power=2),
                      Food("Лекарство", 200, "images/food/medicine.png", 0, medicine_power=10)]

        self.current_item = 0

        self.forward_button = Button("Вперёд", 585, 410, func=self.next_item)
        self.back_button = Button("Назад", 115, 410, func=self.back_item)
        self.buy_button = Button("Купить", 115, 325, func=self.buy_item)
        
        self.render_item()

    def next_item(self):
        if self.current_item != len(self.items) - 1:
            self.current_item += 1
        self.render_item()

    def back_item(self):
        if self.current_item > 0:
            self.current_item -= 1
        self.render_item()

    def buy_item(self):
        current_food = self.items[self.current_item]
        
        # Проверка хватает ли денег
        if self.game.data["money"] >= current_food.price:
            # Списание денег
            self.game.data["money"] -= current_food.price
            current_food.is_bought = True

            self.game.data['satiety'] += current_food.satiety
            if self.game.data['satiety'] > 100:
                self.game.data['satiety'] = 100

        if current_food.medicine_power > 0:
            self.game.data['health'] += current_food.medicine_power
            if self.game.data['health'] > 100:
                self.game.data['health'] = 100

        self.render_item()

    def render_item(self):
        current_item = self.items[self.current_item]
        
        self.item_image = current_item.image
        self.item_rect = self.item_image.get_rect()
        self.item_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        self.price_text = text_render(f"Цена: {current_item.price}")
        self.price_text_rect = self.price_text.get_rect()
        self.price_text_rect.center = (SCREEN_WIDTH // 2, GRID * 18)

        self.name_text = text_render(current_item.name)
        self.name_text_rect = self.name_text.get_rect()
        self.name_text_rect.center = (SCREEN_WIDTH // 2, GRID * 12)

    def draw(self, screen):
        screen.blit(self.menu_page, (0, 0))

        screen.blit(self.item_image, self.item_rect)
        screen.blit(self.price_text, self.price_text_rect)
        screen.blit(self.name_text, self.name_text_rect)

        self.forward_button.draw(screen)
        self.back_button.draw(screen)
        self.buy_button.draw(screen)

class Item:
    def __init__(self, name, price, file, is_using, is_bought):
        self.name = name
        self.price = price
        self.file = file
        self.image = load_image(file, DOG_WIDTH // 1.7, DOG_HEIGHT // 1.7)
        self.is_using = is_using
        self.is_bought = is_bought

        self.full_image = load_image(file, DOG_WIDTH, DOG_HEIGHT)

class ClothesMenu:
    def __init__(self, game, data):
        self.game = game

        self.menu_page = load_image("images/menu/menu_page.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        self.items = []
        for item in data:
            clothes_item = Item(item["name"], item["price"], item['image'], item['is_using'], item['is_bought'])
            self.items.append(clothes_item)

        self.current_item = 0

        self.forward_button = Button("Вперёд", 585, 410, func=self.next_item)
        self.back_button = Button("Назад", 115, 410, func=self.back_item)
        self.buy_button = Button("Купить", 115, 325, func=self.buy_item)
        self.wear_button = Button("Надеть", 585, 325, func=self.wear_item)

            
        self.render_item()

    def next_item(self):
        if self.current_item != len(self.items) - 1:
            self.current_item += 1
        self.render_item()

    def back_item(self):
        if self.current_item > 0:
            self.current_item -= 1
        self.render_item()

    def buy_item(self):
        current_item = self.items[self.current_item]
        
        # Проверка хватает ли денег и не куплен ли уже предмет
        if not current_item.is_bought and self.game.data["money"] >= current_item.price:
            # Списание денег
            self.game.data["money"] -= current_item.price
            current_item.is_bought = True
            
            # Обновление данных в сохранении
            for item_data in self.game.data["clothes"]:
                if item_data["name"] == current_item.name:
                    item_data["is_bought"] = True
                    break
            
            print(f"Куплено: {current_item.name}")
            self.render_item()  # Обновляем отображение
        elif current_item.is_bought:
            print("Уже куплено")
        else:
            print("Недостаточно денег")

    def wear_item(self):
        current_item = self.items[self.current_item]

        if current_item.is_bought:

        # Надеваем текущую вещь
            current_item.is_using = True
            for item_data in self.game.data["clothes"]:
                if item_data["name"] == current_item.name:
                    item_data["is_using"] = current_item.is_using
                    break
        
        # Обновляем одежду на собаке
            self.game.current_clothes = current_item.full_image
        
            print(f"Надето: {current_item.name}")
            self.render_item()
        else:
            print("Сначала нужно купить одежду")
    def get_current_clothes(self):
        for item in self.items:
            if item.is_using:
                return item.full_image
        return None


    def render_item(self):
        current_item = self.items[self.current_item]
        
        self.item_image = current_item.image
        self.item_rect = self.item_image.get_rect()
        self.item_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        self.price_text = text_render(f"Цена: {current_item.price}")
        self.price_text_rect = self.price_text.get_rect()
        self.price_text_rect.center = (SCREEN_WIDTH // 2, GRID * 18)

        self.name_text = text_render(current_item.name)
        self.name_text_rect = self.name_text.get_rect()
        self.name_text_rect.center = (SCREEN_WIDTH // 2, GRID * 12)
        
        # Статус покупки
        if current_item.is_bought:
            self.buy_status_text = text_render("Куплено")
        else:
            self.buy_status_text = text_render("Не куплено")
        
        self.buy_status_rect = self.buy_status_text.get_rect()
        self.buy_status_rect.center = (SCREEN_WIDTH - 220, GRID + 100)
        
        # Статус использования
        if current_item.is_using:
            self.use_status_text = text_render("Надето")
        else:
            self.use_status_text = text_render("Не нaдетo")
        
        self.use_status_rect = self.use_status_text.get_rect()
        self.use_status_rect.center = (SCREEN_WIDTH - 235, GRID + 130)

    def draw(self, screen):
        screen.blit(self.menu_page, (0, 0))

        screen.blit(self.item_image, self.item_rect)
        screen.blit(self.price_text, self.price_text_rect)
        screen.blit(self.name_text, self.name_text_rect)
        screen.blit(self.buy_status_text, self.buy_status_rect) 
        screen.blit(self.use_status_text, self.use_status_rect)

        self.forward_button.draw(screen)
        self.back_button.draw(screen)
        self.buy_button.draw(screen)
        self.wear_button.draw(screen)

class Button:
    def __init__(self, text, x, y, width=BUTTON_WIDTH, height=BUTTIN_HEIGHT, text_font=font, func=None):
        self.func = func

        self.image = load_image("images/button.png", width, height)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.text_font = text_font
        self.text = self.text_font.render(str(text), True, "black")
        self.text_rect = self.text.get_rect()
        self.text_rect.center = self.rect.center

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        screen.blit(self.text, self.text_rect)

    def is_clicked(self, event):
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.func()

class Game:
    def __init__(self):
        
        #   Создание окна
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("Виртуальный питомец")

        # Загрузка данных
        self.load_data()

        self.load_current_clothes()
        
        self.happiness = self.data["happiness"]
        self.satiety = self.data["satiety"]
        self.health = self.data["health"]
        self.money = self.data["money"]
        self.coins_per_second = self.data["coins_per_second"]

        self.mode = "Main"

        # Загрузка фона
        self.background = load_image("images/background.png", SCREEN_WIDTH, SCREEN_HEIGHT)

        # Загрузка изображений кобаки
        self.body = load_image("images/dog.png", DOG_WIDTH, DOG_HEIGHT)

        self.health_icon = load_image("images/health.png", ICON_SIZE, ICON_SIZE)
        self.happiness_icon = load_image("images/happiness.png", ICON_SIZE, ICON_SIZE)
        self.hunger_icon = load_image("images/hunger.png", ICON_SIZE, ICON_SIZE)
        self.money_icon = load_image("images/money.png", ICON_SIZE, ICON_SIZE)

        # Создаём кнопки
        button_x = SCREEN_WIDTH - BUTTON_WIDTH - GRID

        self.eat_button = Button("Еда", button_x, GRID * 9, func=self.food_menu_on)
        self.clothes_button = Button("Одежда", button_x, GRID * 10 + BUTTIN_HEIGHT, func=self.clothes_menu_on)
        self.play_button = Button("Игры", button_x, GRID * 11 + BUTTIN_HEIGHT * 2, func=self.game_on)

        # Создаём события
        self.INCREASE_COINS = pg.USEREVENT + 1
        pg.time.set_timer(self.INCREASE_COINS, 1000)

        self.DECREASE = pg.USEREVENT + 2
        pg.time.set_timer(self.DECREASE, 1000)

        self.clothes_menu = ClothesMenu(self, self.data["clothes"])
        self.food_menu = FoodMenu(self)
        self.minigame_menu = MiniGame(self)

        self.clock = pg.time.Clock()
        self.run()
    
    def load_current_clothes(self):
        self.current_clothes = []
        for item_data in self.data['clothes']:
            if item_data['is_using']:
                clothes = load_image(item_data['image'], DOG_WIDTH, DOG_HEIGHT)
                self.current_clothes.append(clothes)
                

    def clothes_menu_on(self):
        self.mode = "Clothes menu"
        print(self.mode)

    def food_menu_on(self):
        self.mode = "Food menu"
        print(self.mode)

    def game_on(self):
        self.mode = "Mini game"
        print(self.mode)


    def load_data(self):
        try:
            with open("save.json", "r", encoding="utf-8") as file:
                self.data = json.load(file)
        except:
            self.data = {
                "happiness": 99,
                "satiety": 99, 
                "health": 100,
                "money": 2,
                "coins_per_second": 1,
                "clothes": []
            }
    
    def save_data(self):
        with open("saveson", "w", encoding='utf-8') as file:
            json.dump(self.data, file)

    def event(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.mode == "Game over":
                    data = new_game_data

                else:
                    data = {
                        "happiness": self.data['happiness'],
                        "satiety": self.data['satiety'],
                        'health': self.data['health'],
                        'money': self.data['money'],
                        'coins_per_second': self.data['coins_per_second'],
                        'clothes': []
                    }
                    for item in self.clothes_menu.items:
                        data['clothes'].append({'name': item.name,
                                                     'price': item.price,
                                                     'image': item.file,
                                                     'is_using': item.is_using,
                                                     'is_bought': item.is_bought})
                        
                with open("save.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)

                pg.quit()
                exit()

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.mode = "Main"
                    

            if event.type == self.INCREASE_COINS:
                self.data["money"] += self.coins_per_second

            if event.type == self.DECREASE:
                random_movie = random.randint(1, 10)

                if random_movie <= 5:
                    self.data["satiety"] -= 1
                elif random_movie <= 9:
                    self.data["happiness"] -= 1
                else:
                    self.data["health"] -= 1

            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                self.data["money"] += 1

            if self.mode == "Main":
                self.clothes_button.is_clicked(event)
                self.eat_button.is_clicked(event)
                self.play_button.is_clicked(event)
            elif self.mode == "Clothes menu":
                self.clothes_menu.forward_button.is_clicked(event)
                self.clothes_menu.back_button.is_clicked(event)
                self.clothes_menu.buy_button.is_clicked(event)
                self.clothes_menu.wear_button.is_clicked(event)
            elif self.mode == "Food menu":
                self.food_menu.forward_button.is_clicked(event)
                self.food_menu.back_button.is_clicked(event)
                self.food_menu.buy_button.is_clicked(event)


    def update(self):
        self.minigame_menu.update()

        if self.data['happiness'] <= 0 or self.data['satiety'] <= 0 or self.data['health'] <= 0:
            self.mode = "Game over"

    def draw(self):
        # Отрисовка интерфейса
        self.screen.blit(self.background, (0, 0))

        # Отрисовка собаки
        self.screen.blit(self.body, (SCREEN_WIDTH // 2 - DOG_WIDTH // 2, GRID * 10))


        # Отрисовка иконок статусов
        icon_x = GRID * 2
        self.screen.blit(self.health_icon, (icon_x, GRID * 2))
        self.screen.blit(self.happiness_icon, (icon_x, GRID * 2 + ICON_SIZE + GRID))
        self.screen.blit(self.hunger_icon, (icon_x, GRID * 2 + (ICON_SIZE + GRID) * 2))


        money_x = SCREEN_WIDTH - ICON_SIZE - GRID * 2
        money_y = GRID * 2

        money_text = text_render(f"{self.data["money"]}")
        text_width = money_text.get_width()
        # Отрисовка монет
        self.screen.blit(self.money_icon, (money_x, money_y))
        self.screen.blit(money_text, (money_x - text_width - 10, money_y + 25))

        # Отрисовка кнопок
        self.clothes_button.draw(self.screen)
        self.eat_button.draw(self.screen)
        self.play_button.draw(self.screen)
        
        status_x = icon_x + ICON_SIZE + GRID
        self.screen.blit(text_render(f"{self.data["health"]}"), (status_x, GRID * 2 + 20))
        self.screen.blit(text_render(f"{self.data["happiness"]}"), (status_x, GRID * 2 + ICON_SIZE + GRID + 20))
        self.screen.blit(text_render(f"{self.data["satiety"]}"), (status_x, GRID * 2 + (ICON_SIZE + GRID) * 2 + 20))

        # Отрисовка одежды на собаке
        dog_x = SCREEN_WIDTH // 2 - DOG_WIDTH // 2
        dog_y = GRID * 10
        self.screen.blit(self.body, (dog_x, dog_y))

        for item in self.clothes_menu.items:
            if item.is_using:
                self.screen.blit(item.full_image,(dog_x, dog_y))
            

        if self.mode == "Clothes menu":
            self.clothes_menu.draw(self.screen)

        elif self.mode == "Food menu":
            self.food_menu.draw(self.screen)

        elif self.mode == "Mini game":
            self.minigame_menu.draw(self.screen)

        elif self.mode == "Game over":
            text = font_maxi.render("ПРОИГРЫШ", True, 'red')
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(self.background, (0,0))
            self.screen.blit(text, text_rect)


    def run(self):
        while True:
            self.event()
            self.update()
            self.draw()
            pg.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game()