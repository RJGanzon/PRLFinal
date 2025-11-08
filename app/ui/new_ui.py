BASE_DIR = r"C:\Users\hp\Documents\PRL_App-main\app\ui"
import pygame
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import os
import re
import sys
import threading
import datetime
from playsound import playsound
# --- Project Root ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(BASE_DIR)))
sys.path.append(PROJECT_ROOT)
# --- Run Gay Lingo script ---
from gaylingo_interpreter import run_gaylingo
run_gaylingo(os.path.join(PROJECT_ROOT, "controllers", "task_controller.gay"))
# --- Import Controllers ---
from app.controllers import task_controller as controller
# --- Global Configuration ---
COLOR_DARK_GREEN = "#274f46"
COLOR_CARD_GREEN = "#3e635c"
COLOR_LIGHT_BEIGE = "#e3d1ac"
COLOR_GOLD_ACCENT = "#c59f53"
COLOR_DELETE_RED = "#b33939"
pygame.mixer.init()
ASSETS_DIR = os.path.join(os.path.dirname(PROJECT_ROOT), "assets")
BG_IMG = os.path.join(ASSETS_DIR, "bg.png")
LOGO_IMG = os.path.join(ASSETS_DIR, "logo.png")
FAB_IMG = os.path.join(ASSETS_DIR, "floatingbutton.png")
ALARM_SOUND = os.path.join(ASSETS_DIR, "alarm_sound.mp3")
TIME_REGEX = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)H?$")
def normalize_time(t):
    if t == None:
        return None
    
    t = t.strip().upper()
    m = TIME_REGEX.match(t)
    if m == None:
        return None
    
    return f"{m.group(1)}:{m.group(2)}"

class PaAlarmApp:
    def __init__(self, root):
        self.alarm_channel = None
        self.root = root
        self.root.title("PA-ALARM")
        self.root.geometry("800x550")
        self.root.resizable(False, False)
        controller.init()
        self._load_assets()
        if hasattr(self, 'bg_photo'):
            self.bg_label = tk.Label(self.root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.root.configure(bg=COLOR_DARK_GREEN)
        
        self._setup_header()
        self._setup_day_ribbon()
        self._setup_task_list()
        self._setup_fab()
        self.current_day = "SUNDAY"
        self.show_tasks("SUNDAY")
        self.checked_times = set()
        self._schedule_alarm_check()
    
    def _load_assets(self):
        try:
            if os.path.exists(BG_IMG):
                self.bg_img = Image.open(BG_IMG).resize((800, 550))
                self.bg_photo = ImageTk.PhotoImage(self.bg_img)
            
            if os.path.exists(LOGO_IMG):
                self.logo_img = Image.open(LOGO_IMG).resize((760, 100))
                self.logo_photo = ImageTk.PhotoImage(self.logo_img)
            
            if os.path.exists(FAB_IMG):
                self.fab_img = Image.open(FAB_IMG).resize((60, 60))
                self.fab_photo = ImageTk.PhotoImage(self.fab_img)
            
        except Exception as e:
            print("Error loading images:", e)
        
    
    def _setup_header(self):
        if hasattr(self, 'logo_photo'):
            self.logo_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
            self.logo_frame.pack(pady=(15,0))
            self.logo_label = tk.Label(self.logo_frame, image=self.logo_photo, bg=COLOR_DARK_GREEN)
            self.logo_label.pack()
        else:
            tk.Label(self.root, text="PA-ALARM", font=("Arial", 28, "bold"),
            bg=COLOR_DARK_GREEN, fg=COLOR_LIGHT_BEIGE).pack(pady=15)
        
    
    def _setup_day_ribbon(self):
        self.day_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.day_frame.pack(fill="x", pady=10)
        self.day_buttons = {}
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Day.TButton',
        background=COLOR_CARD_GREEN,
        foreground=COLOR_LIGHT_BEIGE,
        font=("Arial", 10, "bold"),
        relief="flat",
        bordercolor=COLOR_DARK_GREEN,
        borderwidth=0,
        padding=[10,5])
        style.map('Day.TButton',
        background=[('active', COLOR_GOLD_ACCENT)],
        foreground=[('active', COLOR_DARK_GREEN)])
        self.center_frame = tk.Frame(self.day_frame, bg=COLOR_DARK_GREEN)
        self.center_frame.pack(expand=True)
        for day in controller.weekdays():
            btn = ttk.Button(self.center_frame, text=day, style='Day.TButton',
            command=lambda d=day: self.show_tasks(d))
            btn.pack(side="left", padx=3, pady=6, ipadx=4, ipady=3)
            self.day_buttons[day] = btn
        
        hist_btn = ttk.Button(self.center_frame, text="HISTORY", style='Day.TButton',
        command=self.show_history)
        hist_btn.pack(side="left", padx=8, pady=6, ipadx=6, ipady=3)
        self.day_buttons["HISTORY"] = hist_btn
    
    def _setup_task_list(self):
        self.task_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.canvas = tk.Canvas(self.task_frame, bg=COLOR_DARK_GREEN, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=COLOR_DARK_GREEN)
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=760)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
    
    def _setup_fab(self):
        self.add_btn_frame = tk.Frame(self.root, bg=COLOR_DARK_GREEN, width=60, height=60)
        self.add_btn_frame.place(relx=0.85, rely=0.88)
        if hasattr(self, 'fab_photo'):
            self.add_btn = tk.Label(self.add_btn_frame, image=self.fab_photo, bg=COLOR_DARK_GREEN)
        else:
            self.add_btn = tk.Canvas(self.add_btn_frame, width=60, height=60, bg=COLOR_DARK_GREEN, highlightthickness=0)
            self.add_btn.create_oval(5,5,55,55, fill=COLOR_GOLD_ACCENT, outline="")
            self.add_btn.create_text(30,30, text="+", font=("Arial",24,"bold"), fill=COLOR_DARK_GREEN)
        
        self.add_btn.pack(fill="both", expand=True)
        self.add_btn.bind("<Button-1>", lambda e: self.open_editor())
    
    def show_tasks(self, day):
        self.current_day = day
        style = ttk.Style()
        style.configure('Gold.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, relief="flat", font=("Arial", 10, "bold"))
        style.map('Gold.TButton', background=[('active', COLOR_GOLD_ACCENT)])
        style.configure('Red.TButton', background=COLOR_DELETE_RED, foreground='white', relief="flat", font=("Arial", 10, "bold"))
        style.map('Red.TButton', background=[('active', COLOR_DELETE_RED)])
        style.configure('Selected.Day.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, font=("Arial", 10, "bold"))
        for d, btn in self.day_buttons.items():
            if d == day:
                btn.configure(style='Selected.Day.TButton')
            else:
                btn.configure(style='Day.TButton')
            
        
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        tasks = controller.list_tasks_for_weekday(day)
        for idx, task in enumerate(tasks):
            self._create_task_card(task, idx)
        
    
    def _create_task_card(self, task, index):
        task_box = tk.Frame(self.scroll_frame, bg=COLOR_CARD_GREEN, padx=15, pady=10)
        task_box.pack(fill="x", pady=8, padx=10, ipadx=4, ipady=4)
        left_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        left_frame.pack(side="left", fill="both", expand=True)
        tk.Label(left_frame, text=f"[{task['priority']}] {task['title']}", font=("Arial", 14, "bold"),
        bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w", pady=(0,2))
        tk.Label(left_frame, text=task["context"], font=("Arial", 8), justify="left", wraplength=450,
        bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")
        time_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        time_frame.pack(side="left", padx=20)
        display_time = f"{task['time']}H"
        tk.Label(time_frame, text=display_time, font=("Arial", 18, "bold"),
        bg=COLOR_CARD_GREEN, fg=COLOR_GOLD_ACCENT).pack(anchor="center")
        right_frame = tk.Frame(task_box, bg=COLOR_CARD_GREEN)
        right_frame.pack(side="right")
        ttk.Button(right_frame, text="Edit",
        command=lambda i=task["id"]: self.open_editor(i),
        style='Gold.TButton').pack(pady=3, ipadx=5, fill='x')
        ttk.Button(right_frame, text="Delete",
        command=lambda i=task["id"]: self.delete_task(i),
        style='Red.TButton').pack(pady=3, ipadx=5, fill='x')
    
    def delete_task(self, task_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            controller.delete_task(task_id)
            if self.current_day == "HISTORY":
                self.show_history()
            else:
                self.show_tasks(self.current_day)
            
        
    
    def open_editor(self, task_id = None):
        editor = tk.Toplevel(self.root)
        editor.title("Task Editor")
        editor.geometry("450x450")
        editor.resizable(False, False)
        editor.configure(bg=COLOR_DARK_GREEN)
        is_editing = task_id is not None
        editor.title(f"{'Edit' if is_editing else 'Add'} Task for {self.current_day}")
        # -- Entry fields --
        tk.Label(editor, text="TITLE:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial", 14, "bold")).pack(anchor="w", padx=25, pady=(15,2))
        title_entry = tk.Entry(editor, width=40, font=("Arial",12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        title_entry.pack(padx=25, pady=4, ipady=5, fill='x')
        tk.Label(editor, text="CONTEXT:", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial",14,"bold")).pack(anchor="w", padx=25, pady=(15,2))
        context_text = tk.Text(editor, width=40, height=5, font=("Arial",11), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        context_text.pack(padx=25, pady=4, fill='x')
        tk.Label(editor, text="TIME (e.g., 07:00H, 14:30H):", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial",14,"bold")).pack(anchor="w", padx=25, pady=(15,2))
        time_entry = tk.Entry(editor, width=20, font=("Arial",12), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE, insertbackground=COLOR_LIGHT_BEIGE, bd=0, relief="flat", highlightbackground=COLOR_GOLD_ACCENT, highlightthickness=1)
        time_entry.pack(padx=25, pady=4, ipady=5, fill='x')
        tk.Label(editor, text="PRIORITY (1=Highest, 5=Lowest):", fg=COLOR_LIGHT_BEIGE, bg=COLOR_DARK_GREEN, font=("Arial",12,"bold")).pack(anchor="w", padx=25, pady=(10,2))
        priority_cb = ttk.Combobox(editor, values=[1,2,3,4,5], state='readonly', width=5)
        priority_cb.set(3)
        priority_cb.pack(padx=25, pady=(0,8))
        if is_editing:
            tasks = controller.list_tasks_for_weekday(self.current_day)
            for t in tasks:
                if t["id"] == task_id:
                    title_entry.insert(0, t["title"])
                    context_text.insert("1.0", t["context"])
                    time_entry.insert(0, t["time"])
                    priority_cb.set(t["priority"])
                    break
                
            
        
        editor.transient(self.root)
        editor.grab_set()
        def save_task():
            title = title_entry.get().strip()
            context = context_text.get("1.0", "end-1c").strip()
            time_raw = time_entry.get().strip()
            normalized = normalize_time(time_raw)
            if not title or normalized == None:
                messagebox.showwarning("Warning", "Title and Time are required! Use HH:MM or HH:MMH.", parent=editor)
                return
            
            priority = int(priority_cb.get() or 3)
            if is_editing:
                controller.edit_task(task_id, title=title, context=context, time=normalized, priority=priority, weekday=self.current_day)
            else:
                controller.create_task(title=title, context=context, time=normalized, priority=priority, weekday=self.current_day)
            
            editor.destroy()
            if self.current_day == "HISTORY":
                self.show_history()
            else:
                self.show_tasks(self.current_day)
            
        
        style = ttk.Style()
        style.configure('Gold.TButton', background=COLOR_GOLD_ACCENT, foreground=COLOR_DARK_GREEN, relief="flat", font=("Arial", 10, "bold"))
        ttk.Button(editor, text="✓ DONE", command=save_task, style='Gold.TButton').pack(pady=(20,10), ipadx=20, ipady=8)
    
    def _schedule_alarm_check(self):
        self._check_alarm()
        self.root.after(1000, self._schedule_alarm_check)
    
    def _check_alarm(self):
        now = datetime.datetime.now()
        current_time = now.strftime("%H:%M")
        current_weekday = now.strftime("%A").upper()
        if current_weekday not in controller.weekdays():
            return
        
        if now.second == 0:
            self.checked_times.clear()
        
        tasks = controller.list_tasks_for_weekday(current_weekday)
        for t in tasks:
            if t["time"] == current_time:
                key = (t["id"], current_time)
                if key not in self.checked_times:
                    self.checked_times.add(key)
                    if os.path.exists(ALARM_SOUND):
                        sound = pygame.mixer.Sound(ALARM_SOUND)
                        self.alarm_channel = sound.play(-1)
                    else:
                        print(ALARM_SOUND)
                    
                    controller.delete_task(t["id"])
                    messagebox.showinfo("Alarm", f"{t['title']}\n\n{t['context']}")
                    # Stop alarm after pressing OK
                    if (self.alarm_channel):
                        self.alarm_channel.stop()
                    
                    self.show_tasks(current_weekday)
                
            
        
    
    def show_history(self):
        self.current_day = "HISTORY"
        for d, btn in self.day_buttons.items():
            if d == "HISTORY":
                btn.configure(style='Selected.Day.TButton')
            if d in controller.weekdays():
                btn.configure(style='Day.TButton')
            
        
        for w in self.scroll_frame.winfo_children():
            w.destroy()
        
        deleted = controller.list_deleted_tasks()
        if not deleted:
            tk.Label(self.scroll_frame, text="No history yet.", bg=COLOR_DARK_GREEN, fg=COLOR_LIGHT_BEIGE, font=("Arial",12)).pack(pady=20)
            return
        
        for t in deleted:
            self._create_history_card(t)
        
    
    def _create_history_card(self, task):
        box = tk.Frame(self.scroll_frame, bg=COLOR_CARD_GREEN, padx=15, pady=10)
        box.pack(fill="x", pady=8, padx=10)
        left = tk.Frame(box, bg=COLOR_CARD_GREEN)
        left.pack(side="left", fill="both", expand=True)
        tk.Label(left, text=f"[{task['priority']}] {task['title']}", font=("Arial",14,"bold"), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")
        tk.Label(left, text=f"{task['weekday']} • {task['time']}H", font=("Arial",9), bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")
        tk.Label(left, text=task['context'], font=("Arial",8), wraplength=450, justify="left", bg=COLOR_CARD_GREEN, fg=COLOR_LIGHT_BEIGE).pack(anchor="w")
        right = tk.Frame(box, bg=COLOR_CARD_GREEN)
        right.pack(side="right")
        ttk.Button(right, text="Restore", command=lambda i=task["id"]: self._restore_task(i), style='Gold.TButton').pack(pady=3, ipadx=5, fill='x')
        ttk.Button(right, text="Permanently Delete", command=lambda i=task["id"]: self._permanently_delete_task(i), style='Red.TButton').pack(pady=3, ipadx=5, fill='x')
    
    def _restore_task(self, task_id):
        controller.restore_task(task_id)
        self.show_history()
    
    def _permanently_delete_task(self, task_id):
        if messagebox.askyesno("Permanently delete", "This will remove the task permanently. Continue?"):
            controller.permanently_delete_task(task_id)
            self.show_history()
        
    

def main():
    root = tk.Tk()
    app = PaAlarmApp(root)
    root.mainloop()

main()