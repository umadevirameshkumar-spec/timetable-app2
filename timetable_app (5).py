import random
from datetime import datetime, timedelta
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, Line

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
default_subjects = ["Maths", "Science", "English", "Tamil", "Social"]


class TimeTableApp(App):

    def build(self):
        self.subjects = default_subjects.copy()  # Current subjects list

        root = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # ===== Header =====
        title = Label(
            text="📚 SMART SCHOOL TIMETABLE",
            font_size=22,
            size_hint_y=None,
            height=40
        )
        root.add_widget(title)

        # ===== Inputs =====
        self.start_input = TextInput(
            text="09:00", hint_text="Start Time (HH:MM)", size_hint_y=None, height=40
        )
        self.period_input = TextInput(
            text="45", hint_text="Period Duration (minutes)", size_hint_y=None, height=40
        )
        self.break_input = TextInput(
            text="10", hint_text="Short Break Duration (minutes)", size_hint_y=None, height=40
        )
        self.period_count_input = TextInput(
            text="8", hint_text="Number of Periods Per Day", size_hint_y=None, height=40
        )

        root.add_widget(self.start_input)
        root.add_widget(self.period_input)
        root.add_widget(self.break_input)
        root.add_widget(self.period_count_input)

        # ===== Add/Remove Subjects =====
        self.subject_input = TextInput(
            hint_text="Enter Subject Name", size_hint_y=None, height=40
        )
        add_btn = Button(text="Add Subject", size_hint_y=None, height=40)
        add_btn.bind(on_press=self.add_subject)
        remove_btn = Button(text="Remove Subject", size_hint_y=None, height=40)
        remove_btn.bind(on_press=self.remove_subject)

        root.add_widget(self.subject_input)
        root.add_widget(add_btn)
        root.add_widget(remove_btn)

        # ===== Generate Button =====
        generate_btn = Button(
            text="Generate Timetable", size_hint_y=None, height=45
        )
        generate_btn.bind(on_press=self.generate_grid)
        root.add_widget(generate_btn)

        # ===== Scrollable Grid =====
        self.scroll = ScrollView()
        root.add_widget(self.scroll)

        # Generate default timetable
        self.generate_grid(None)

        return root

    # ===== Helper: Create a cell =====
    def create_cell(self, text, bg_color=(1, 1, 1, 1), height=50, bold=False):
        box = BoxLayout(size_hint_y=None, height=height)
        with box.canvas.before:
            Color(*bg_color)
            rect = Rectangle(size=box.size, pos=box.pos)
        box.bind(size=lambda instance, value: setattr(rect, 'size', value))
        box.bind(pos=lambda instance, value: setattr(rect, 'pos', value))
        lbl = Label(text=text, bold=bold, color=(0, 0, 0, 1))
        box.add_widget(lbl)
        return box

    # ===== Add Subject =====
    def add_subject(self, instance):
        new_subject = self.subject_input.text.strip()
        if new_subject and new_subject not in self.subjects:
            self.subjects.append(new_subject)
            self.subject_input.text = ""
            self.generate_grid(None)

    # ===== Remove Subject =====
    def remove_subject(self, instance):
        subject = self.subject_input.text.strip()
        if subject in self.subjects:
            self.subjects.remove(subject)
            self.subject_input.text = ""
            self.generate_grid(None)

    # ===== Generate Grid Timetable =====
    def generate_grid(self, instance):
        try:
            total_periods = int(self.period_count_input.text)
            period_minutes = int(self.period_input.text)
            break_minutes = int(self.break_input.text)
            start_time_str = self.start_input.text

            grid = GridLayout(
                cols=total_periods + 2,
                size_hint_y=None,
                spacing=3,
                padding=5
            )
            grid.bind(minimum_height=grid.setter('height'))

            # ===== Header Row =====
            grid.add_widget(self.create_cell("Day", (0.6, 0.8, 1, 1), bold=True))
            for i in range(1, total_periods + 1):
                grid.add_widget(self.create_cell(f"P{i}", (0.6, 0.8, 1, 1), bold=True))
            grid.add_widget(self.create_cell("Lunch", (1, 0.8, 0.6, 1), bold=True))

            # ===== Days =====
            for day in days:
                grid.add_widget(self.create_cell(day, (0.8, 1, 0.8, 1), bold=True))
                current_time = datetime.strptime(start_time_str, "%H:%M")

                # Fill subjects, repeat if needed
                daily_subjects = []
                while len(daily_subjects) < total_periods:
                    temp = self.subjects.copy()
                    random.shuffle(temp)
                    daily_subjects.extend(temp)
                daily_subjects = daily_subjects[:total_periods]

                for p in range(1, total_periods + 1):
                    subject = daily_subjects[p - 1]
                    end_time = current_time + timedelta(minutes=period_minutes)
                    time_text = f"{subject}\n{current_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}"
                    grid.add_widget(self.create_cell(time_text, (1, 1, 1, 1)))
                    current_time = end_time

                    # Short break after period 2 & 5
                    if p in [2, 5]:
                        current_time += timedelta(minutes=break_minutes)
                    # Lunch after 4th period
                    if p == 4:
                        current_time += timedelta(minutes=30)

                # Lunch cell
                grid.add_widget(self.create_cell("🍱 30 Min", (1, 0.9, 0.6, 1)))

            # ===== Add thin vertical lines for breaks =====
            with grid.canvas.after:
                Color(0, 0, 0, 1)  # black line
                width = grid.width / (total_periods + 2)
                # after period 2
                Line(points=[2*width, 0, 2*width, grid.height], width=1)
                # after period 4 (lunch)
                Line(points=[4*width, 0, 4*width, grid.height], width=1)
                # after period 5
                Line(points=[5*width, 0, 5*width, grid.height], width=1)

            self.scroll.clear_widgets()
            self.scroll.add_widget(grid)

        except Exception as e:
            self.scroll.clear_widgets()
            self.scroll.add_widget(Label(text=f"Error: {str(e)}"))


if __name__ == "__main__":
    TimeTableApp().run()