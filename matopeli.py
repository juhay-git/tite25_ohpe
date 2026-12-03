import sys
import random

from PySide6.QtWidgets import QApplication, QGraphicsView, QGraphicsScene
from PySide6.QtGui import QPainter, QPen, QBrush, QFont
from PySide6.QtCore import QUrl, Qt, QTimer
from PySide6.QtMultimedia import QSoundEffect


# Vakiot
CELL_SIZE = 20
GRID_WIDTH = 20
GRID_HEIGHT = 15


class SnakeGame(QGraphicsView):
    def __init__(self):
        super().__init__()

        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.Antialiasing)
        self.setSceneRect(0, 0, CELL_SIZE * GRID_WIDTH, CELL_SIZE * GRID_HEIGHT)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_game)

        self.score = 0

        self.pickupEffect = QSoundEffect()
        self.pickupEffect.setSource(QUrl.fromLocalFile("./Pickup.wav"))

        self.gameOverEffect = QSoundEffect()
        self.gameOverEffect.setSource(QUrl.fromLocalFile("./GameOver.wav"))

        self.game_started = False
        self.init_screen()

    def keyPressEvent(self, event):
        key = event.key()

        if not self.game_started:
            if key == event.key():
                self.game_started = True
                self.scene().clear()
                self.start_game()

        # Vaihdetaan suuntaa, jos nuoli ei osoita vastakkaiseen suuntaan.
        if key == Qt.Key_Left and self.direction != Qt.Key_Right:
            self.direction = key
        elif key == Qt.Key_Right and self.direction != Qt.Key_Left:
            self.direction = key
        elif key == Qt.Key_Up and self.direction != Qt.Key_Down:
            self.direction = key
        elif key == Qt.Key_Down and self.direction != Qt.Key_Up:
            self.direction = key

    def update_game(self):
        head_x, head_y = self.snake[0]

        if self.direction == Qt.Key_Left:
            new_head = (head_x - 1, head_y)
        elif self.direction == Qt.Key_Right:
            new_head = (head_x + 1, head_y)
        elif self.direction == Qt.Key_Up:
            new_head = (head_x, head_y - 1)
        elif self.direction == Qt.Key_Down:
            new_head = (head_x, head_y + 1)

        # Pelialueen rajat
        if new_head in self.snake or not (0 <= new_head[0] < GRID_WIDTH) or not (0 <= new_head[1] < GRID_HEIGHT):
            self.timer.stop()
             # Game over text
            game_over_text = self.scene().addText("Game Over", QFont("Arial", 24))
            text_width = game_over_text.boundingRect().width()
            text_x = (self.width() - text_width) / 2
            game_over_text.setPos(text_x, GRID_HEIGHT * CELL_SIZE / 2)
            self.gameOverEffect.play()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.food = self.spawn_food()
            self.score += 1
            
            if self.score == self.level_limit:
                self.level_limit += 5
                self.timer_delay *= 0.9
                self.timer.setInterval(self.timer_delay)
            self.pickupEffect.play()

        else:
            self.snake.pop()

        if self.score == self.level_limit:
            self.level_limit += 5
            self.timer_delay *= 0.9
            self.timer.setInterval(self.timer_delay)
    
        self.print_game()

    def print_game(self):
        self.scene().clear()

        # Piirretään jokainen madon pala vihreänä neliönä.
        for x, y in self.snake:
            self.scene().addRect(
                x * CELL_SIZE, y * CELL_SIZE,
                CELL_SIZE, CELL_SIZE,
                QPen(Qt.darkGreen), QBrush(Qt.green)
            )

        # Piirretään ruoka punaisena ympyränä.
        food_x, food_y = self.food
        self.scene().addEllipse(
            food_x * CELL_SIZE, food_y * CELL_SIZE,
            CELL_SIZE, CELL_SIZE,
            QPen(Qt.darkRed), QBrush(Qt.red)
        )

        self.scene().addText(f"Score: {self.score}", QFont("Arial", 12))

    def spawn_food(self):
        # Arvotaan ruoka ruutuun, jossa ei ole matoa.
        vapaat_ruudut = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        return random.choice(vapaat_ruudut)

    # add food
    def spawn_food(self):
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if (x, y) not in self.snake:
                return x, y

    def start_game(self):
        self.direction = Qt.Key_Right
        self.snake = [(5, 5), (5, 6), (5, 7)]
        self.food = self.spawn_food()

        self.level_limit = 5
        self.timer_delay = 300

        self.print_game()
        self.timer.start(300)
        # for levels
        self.level_limit = 5
        self.timer_delay = 300
        self.timer.start(self.timer_delay)
        
    def init_screen(self):
        start_text = self.scene().addText("Press any key to start", QFont("Arial", 18))
        text_width = start_text.boundingRect().width()
        text_x = (self.width() - text_width) / 5
        start_text.setPos(text_x, GRID_HEIGHT * CELL_SIZE / 2)

def main():
    app = QApplication(sys.argv)
    game = SnakeGame()
    game.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()