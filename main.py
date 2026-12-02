from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.utils import get_color_from_hex
import random

# STAR MASTER - Android edition
# Controls: touch the screen to move the catcher horizontally.

Window.clearcolor = get_color_from_hex("#071326")

class GameField(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stars = []
        self.score = 0
        self.lives = 3
        self.running = False
        self.catch_x = 0
        self.bind(size=self.draw, pos=self.draw)
        Clock.schedule_interval(self.update, 1 / 60)

    def start(self):
        self.stars = []
        self.score = 0
        self.lives = 3
        self.running = True
        self.catch_x = self.center_x
        self.draw()

    def on_touch_down(self, touch):
        if self.running:
            self.catch_x = touch.x
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.running:
            self.catch_x = touch.x
            return True
        return super().on_touch_move(touch)

    def update(self, dt):
        if not self.running:
            return
        if random.random() < 0.035:
            self.stars.append([random.uniform(self.x + dp(18), self.right - dp(18)),
                               self.top + dp(10), random.uniform(dp(170), dp(260))])
        catcher_y = self.y + dp(42)
        catcher_w = dp(90)
        for star in self.stars[:]:
            star[1] -= star[2] * dt
            if star[1] <= catcher_y + dp(22) and abs(star[0] - self.catch_x) < catcher_w / 2:
                self.stars.remove(star)
                self.score += 1
            elif star[1] < self.y:
                self.stars.remove(star)
                self.lives -= 1
                if self.lives <= 0:
                    self.running = False
                    app = App.get_running_app()
                    app.end_game(self.score)
                    return
        self.draw()
        app = App.get_running_app()
        app.update_hud(self.score, self.lives)

    def draw(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(*get_color_from_hex("#071326"))
            Rectangle(pos=self.pos, size=self.size)
            # subtle stars in the background
            Color(0.35, 0.55, 0.85, 0.35)
            for i in range(24):
                x = self.x + (i * 97 % max(1, int(self.width)))
                y = self.y + (i * 151 % max(1, int(self.height)))
                Ellipse(pos=(x, y), size=(dp(2), dp(2)))
            # falling stars
            for x, y, speed in self.stars:
                Color(*get_color_from_hex("#FFD84D"))
                Ellipse(pos=(x - dp(11), y - dp(11)), size=(dp(22), dp(22)))
                Color(1, 1, 1, 0.75)
                Ellipse(pos=(x - dp(4), y - dp(4)), size=(dp(8), dp(8)))
            # catcher
            Color(*get_color_from_hex("#35D6FF"))
            Rectangle(pos=(self.catch_x - dp(48), self.y + dp(25)),
                      size=(dp(96), dp(16)))
            Color(*get_color_from_hex("#B8F4FF"))
            Rectangle(pos=(self.catch_x - dp(35), self.y + dp(41)),
                      size=(dp(70), dp(5)))

class PlayScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = FloatLayout()
        self.field = GameField(size_hint=(1, 1))
        root.add_widget(self.field)
        self.hud = Label(text="SCORE: 0        LIVES: 3", size_hint=(1, None),
                         height=dp(55), pos_hint={"top": 1},
                         bold=True, font_size="20sp", color=get_color_from_hex("#FFFFFF"))
        root.add_widget(self.hud)
        self.add_widget(root)

class StarMasterApp(App):
    def build(self):
        self.sm = ScreenManager()
        self.menu = Screen(name="menu")
        layout = FloatLayout()
        title = Label(text="[b]STAR MASTER[/b]", markup=True, font_size="38sp",
                      color=get_color_from_hex("#FFD84D"),
                      size_hint=(1, None), height=dp(90), pos_hint={"center_x": .5, "center_y": .68})
        subtitle = Label(text="Catch the falling stars!", font_size="18sp",
                         color=get_color_from_hex("#D8E9FF"),
                         size_hint=(1, None), height=dp(50), pos_hint={"center_x": .5, "center_y": .57})
        start = Button(text="START", size_hint=(.62, None), height=dp(58),
                       pos_hint={"center_x": .5, "center_y": .40},
                       background_normal="", background_color=get_color_from_hex("#16A8D8"),
                       font_size="22sp", bold=True)
        start.bind(on_release=self.start_game)
        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(start)
        self.menu.add_widget(layout)
        self.play = PlayScreen(name="play")
        self.sm.add_widget(self.menu)
        self.sm.add_widget(self.play)
        return self.sm

    def start_game(self, *_):
        self.sm.current = "play"
        self.play.field.start()
        self.update_hud(0, 3)

    def update_hud(self, score, lives):
        self.play.hud.text = f"SCORE: {score}        LIVES: {lives}"

    def end_game(self, score):
        screen = Screen(name="over")
        layout = FloatLayout()
        title = Label(text="[b]GAME OVER[/b]", markup=True, font_size="36sp",
                      color=get_color_from_hex("#FF647C"),
                      size_hint=(1, None), height=dp(80),
                      pos_hint={"center_x": .5, "center_y": .66})
        result = Label(text=f"Your score: {score}", font_size="23sp",
                       color=get_color_from_hex("#FFFFFF"),
                       size_hint=(1, None), height=dp(50),
                       pos_hint={"center_x": .5, "center_y": .54})
        again = Button(text="PLAY AGAIN", size_hint=(.68, None), height=dp(58),
                       pos_hint={"center_x": .5, "center_y": .38},
                       background_normal="", background_color=get_color_from_hex("#16A8D8"),
                       font_size="20sp", bold=True)
        again.bind(on_release=lambda *_: self.start_game())
        layout.add_widget(title)
        layout.add_widget(result)
        layout.add_widget(again)
        screen.add_widget(layout)
        if self.sm.has_screen("over"):
            self.sm.remove_widget(self.sm.get_screen("over"))
        self.sm.add_widget(screen)
        self.sm.current = "over"

if __name__ == "__main__":
    StarMasterApp().run()
