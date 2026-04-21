import json
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle
from kivy.core.window import Window
from kivy.metrics import dp

class BlockWidget(Widget):
    def __init__(self, data, theme, cell_size, ox, oy, **kwargs):
        super().__init__(**kwargs)
        self.grid_x, self.grid_y = data['x'], data['y']
        self.length, self.orient = data['len'], data['orient']
        self.is_target = data.get('target', False)
        self.theme, self.cell_size = theme, cell_size
        self.ox, self.oy = ox, oy
        self.update_canvas()

    def update_canvas(self):
        self.canvas.clear()
        with self.canvas:
            # اختيار اللون بناءً على تصميم المستوى الحالي
            color = self.theme['target'] if self.is_target else self.theme['block']
            Color(*color)
            
            # حساب الأبعاد بناءً على الاتجاه (أفقي H أو عمودي V)
            w = (self.length * self.cell_size - dp(4)) if self.orient == 'H' else (self.cell_size - dp(4))
            h = (self.cell_size - dp(4)) if self.orient == 'H' else (self.length * self.cell_size - dp(4))
            
            x = self.ox + self.grid_x * self.cell_size + dp(2)
            y = self.oy + self.grid_y * self.cell_size + dp(2)
            
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[dp(12)])

class UnblockMaster(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_levels()
        self.current_lv = 0
        self.setup_level()

    def load_levels(self):
        # تحميل بيانات المستويات من ملف خارجي لسهولة التطوير
        try:
            with open('levels.json', 'r', encoding='utf-8') as f:
                self.levels_data = json.load(f)['levels']
        except:
            # بيانات احتياطية في حال فقدان الملف
            self.levels_data = [{"id":1, "theme":{"bg":[0.1,0.1,0.1,1],"block":[0.5,0.5,0.5,1],"target":[1,0,0,1]}, "blocks":[]}]

    def setup_level(self):
        self.clear_widgets()
        level = self.levels_data[self.current_lv]
        Window.clearcolor = level['theme']['bg']
        
        # حساب مقاسات الشبكة لتناسب أي هاتف
        self.cell_size = min(Window.width, Window.height) / 7
        self.ox = (Window.width - self.cell_size * 6) / 2
        self.oy = (Window.height - self.cell_size * 6) / 2
        
        self.blocks = []
        for b_data in level['blocks']:
            block = BlockWidget(b_data, level['theme'], self.cell_size, self.ox, self.oy)
            self.add_widget(block)
            self.blocks.append(block)

    def on_touch_move(self, touch):
        for b in self.blocks:
            if b.collide_point(*touch.down_pos):
                nx = int((touch.x - self.ox) / self.cell_size)
                ny = int((touch.y - self.oy) / self.cell_size)
                
                # التحقق من الحدود ومنع الكتل من الخروج
                if b.orient == 'H':
                    if 0 <= nx <= 6 - b.length:
                        b.grid_x = nx
                else:
                    if 0 <= ny <= 6 - b.length:
                        b.grid_y = ny
                
                b.update_canvas()
                # التحقق من الفوز (وصول القطعة الحمراء للمخرج)
                if b.is_target and b.grid_x >= 4:
                    self.win_level()
                return True

    def win_level(self):
        self.current_lv = (self.current_lv + 1) % len(self.levels_data)
        self.setup_level()

class UnblockMasterApp(App):
    def build(self):
        return UnblockMaster()

if __name__ == '__main__':
    UnblockMasterApp().run()
