import tkinter as tk
from tkinter import ttk
import random
import math
import time

class Particle:
    def __init__(self, x, y, color, size, vx, vy, gravity, decay, wind):
        self.x = x
        self.y = y
        self.color = color
        self.initial_size = size
        self.size = size
        self.vx = vx
        self.vy = vy
        self.gravity = gravity
        self.decay = decay
        self.wind = wind
        self.life = 1.0  # From 1.0 to 0.0
        self.time_offset = random.uniform(0, 100) # For unique wave motion

    def update(self, canvas_width, canvas_height):
        # Apply gravity
        self.vy += self.gravity
        # Apply wind / wave sway
        self.vx += math.sin(time.time() * 5 + self.time_offset) * self.wind
        
        # Move
        self.x += self.vx
        self.y += self.vy
        
        # Decay life and size
        self.life -= self.decay
        self.size = max(1, self.initial_size * self.life)
        
        # Bounce off boundaries with damping
        if self.x - self.size < 0:
            self.x = self.size
            self.vx *= -0.7
        elif self.x + self.size > canvas_width:
            self.x = canvas_width - self.size
            self.vx *= -0.7
            
        if self.y + self.size > canvas_height:
            self.y = canvas_height - self.size
            self.vy *= -0.6
            self.vx *= 0.8  # Friction on floor
        elif self.y - self.size < 0:
            self.y = self.size
            self.vy *= -0.7

def interpolate_color(hex_color, bg_color, factor):
    """Interpolates between hex_color and bg_color by a factor [0.0, 1.0]."""
    r1, g1, b1 = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    r2, g2, b2 = int(bg_color[1:3], 16), int(bg_color[3:5], 16), int(bg_color[5:7], 16)
    
    r = int(r2 + (r1 - r2) * factor)
    g = int(g2 + (g1 - g2) * factor)
    b = int(b2 + (b1 - b2) * factor)
    
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"

class NeonSandboxApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Neon Particle Sandbox")
        self.root.geometry("1100x750")
        self.root.resizable(False, False)
        self.root.configure(bg="#0c0d16")
        
        # Color Palettes
        self.themes = {
            "Cyberpunk": ["#00f0ff", "#ff007f", "#bd00ff", "#fffb00"],
            "Aurora": ["#39ff14", "#00f0ff", "#00ffaa", "#7df9ff"],
            "Inferno": ["#ff2e2e", "#ff7b00", "#ffb700", "#ff007f"],
            "Rainbow": ["#ff0000", "#ff7f00", "#ffff00", "#00ff00", "#0000ff", "#4b0082", "#9400d3"],
            "Electric": ["#00d2ff", "#3a7bd5", "#00ffcc", "#8a2be2"]
        }
        self.current_theme = "Cyberpunk"
        self.bg_color = "#07080f"
        
        # Simulation Settings
        self.gravity = tk.DoubleVar(value=0.15)
        self.wind = tk.DoubleVar(value=0.08)
        self.particle_size = tk.DoubleVar(value=8.0)
        self.decay_rate = tk.DoubleVar(value=0.015)
        self.auto_fountain = tk.BooleanVar(value=True)
        
        self.particles = []
        
        self.setup_ui()
        self.setup_bindings()
        self.run_loop()
        
    def setup_ui(self):
        # Sidebar Frame (Controls)
        sidebar = tk.Frame(self.root, bg="#121424", width=280, height=750)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Title
        title_label = tk.Label(sidebar, text="NEON SANDBOX", font=("Segoe UI", 20, "bold"), fg="#00f0ff", bg="#121424")
        title_label.pack(pady=25)
        
        subtitle_label = tk.Label(sidebar, text="Interactive Physics Engine", font=("Segoe UI", 9, "italic"), fg="#a0a5c0", bg="#121424")
        subtitle_label.pack(pady=(0, 20))
        
        # Divider line
        divider = tk.Frame(sidebar, height=2, bg="#20233d")
        divider.pack(fill="x", padx=20, pady=10)
        
        # Controls Frame
        controls_frame = tk.Frame(sidebar, bg="#121424")
        controls_frame.pack(fill="both", expand=True, padx=20)
        
        # Auto Fountain Toggle Button
        self.fountain_btn = tk.Button(
            controls_frame, 
            text="Fountain: ON", 
            font=("Segoe UI", 11, "bold"), 
            bg="#00ffcc", 
            fg="#07080f", 
            activebackground="#00f0ff",
            relief="flat", 
            bd=0, 
            command=self.toggle_fountain,
            cursor="hand2"
        )
        self.fountain_btn.pack(fill="x", pady=10)
        
        # Theme Selector
        lbl_theme = tk.Label(controls_frame, text="Color Theme", font=("Segoe UI", 10, "bold"), fg="#e0e2eb", bg="#121424")
        lbl_theme.pack(anchor="w", pady=(15, 5))
        
        self.theme_var = tk.StringVar(value="Cyberpunk")
        theme_menu = ttk.Combobox(controls_frame, textvariable=self.theme_var, values=list(self.themes.keys()), state="readonly")
        theme_menu.pack(fill="x", pady=5)
        theme_menu.bind("<<ComboboxSelected>>", self.change_theme)
        
        # Sliders
        # 1. Gravity
        self.create_slider(controls_frame, "Gravity", self.gravity, 0.0, 0.8)
        # 2. Wind/Sway
        self.create_slider(controls_frame, "Sway / Wind", self.wind, 0.0, 0.5)
        # 3. Particle Size
        self.create_slider(controls_frame, "Particle Size", self.particle_size, 3.0, 25.0)
        # 4. Decay Rate (Fade)
        self.create_slider(controls_frame, "Decay Rate (Fade)", self.decay_rate, 0.005, 0.05)
        
        # Spacer
        tk.Frame(controls_frame, bg="#121424", height=30).pack()
        
        # Clear Button
        clear_btn = tk.Button(
            controls_frame, 
            text="Clear Canvas", 
            font=("Segoe UI", 11, "bold"), 
            bg="#ff007f", 
            fg="#ffffff", 
            activebackground="#ff52a2",
            relief="flat", 
            bd=0, 
            command=self.clear_particles,
            cursor="hand2"
        )
        clear_btn.pack(fill="x", pady=10)
        
        # Instructions Info Card
        info_frame = tk.Frame(controls_frame, bg="#1b1e36", bd=1, relief="solid")
        info_frame.pack(fill="x", side="bottom", pady=20)
        info_lbl = tk.Label(
            info_frame, 
            text="💡 Tip:\nClick and drag mouse\non the canvas to paint\nwith glowing neon energy!", 
            font=("Segoe UI", 9), 
            fg="#a0a5c0", 
            bg="#1b1e36",
            justify="center",
            pady=10
        )
        info_lbl.pack()
        
        # Canvas Frame (Right Side)
        canvas_container = tk.Frame(self.root, bg="#07080f", bd=0)
        canvas_container.pack(side="right", fill="both", expand=True)
        
        self.canvas = tk.Canvas(canvas_container, bg=self.bg_color, highlightthickness=0, width=820, height=750)
        self.canvas.pack(fill="both", expand=True)
        
    def create_slider(self, parent, label_text, variable, min_val, max_val):
        lbl = tk.Label(parent, text=label_text, font=("Segoe UI", 10), fg="#a0a5c0", bg="#121424")
        lbl.pack(anchor="w", pady=(12, 2))
        slider = ttk.Scale(parent, from_=min_val, to=max_val, variable=variable, orient="horizontal")
        slider.pack(fill="x", pady=2)
        
    def setup_bindings(self):
        # Draw on click/drag
        self.canvas.bind("<B1-Motion>", self.spawn_at_mouse)
        self.canvas.bind("<Button-1>", self.spawn_at_mouse)
        
    def toggle_fountain(self):
        is_on = self.auto_fountain.get()
        self.auto_fountain.set(not is_on)
        if not is_on:
            self.fountain_btn.config(text="Fountain: ON", bg="#00ffcc", fg="#07080f")
        else:
            self.fountain_btn.config(text="Fountain: OFF", bg="#3a3d52", fg="#a0a5c0")
            
    def change_theme(self, event=None):
        self.current_theme = self.theme_var.get()
        
    def spawn_at_mouse(self, event):
        x, y = event.x, event.y
        theme_colors = self.themes[self.current_theme]
        for _ in range(3):  # Spawn multiple particles per drag event for density
            color = random.choice(theme_colors)
            size = self.particle_size.get() * random.uniform(0.6, 1.2)
            vx = random.uniform(-4, 4)
            vy = random.uniform(-6, 2)
            decay = self.decay_rate.get() * random.uniform(0.8, 1.2)
            p = Particle(x, y, color, size, vx, vy, self.gravity.get(), decay, self.wind.get())
            self.particles.append(p)
            
    def clear_particles(self):
        self.particles.clear()
        self.canvas.delete("all")
        
    def run_loop(self):
        # 1. Spawn automatic fountain if enabled
        if self.auto_fountain.get():
            x = 410  # Center of canvas
            y = 700  # Bottom of canvas
            theme_colors = self.themes[self.current_theme]
            for _ in range(2):
                color = random.choice(theme_colors)
                size = self.particle_size.get() * random.uniform(0.5, 1.0)
                vx = random.uniform(-2.5, 2.5)
                vy = random.uniform(-14, -8)  # Shoot upwards
                decay = self.decay_rate.get() * random.uniform(0.7, 1.3)
                p = Particle(x, y, color, size, vx, vy, self.gravity.get(), decay, self.wind.get())
                self.particles.append(p)
                
        # 2. Update and draw particles
        self.canvas.delete("all")
        
        # Keep track of active particles
        active_particles = []
        
        for p in self.particles:
            p.gravity = self.gravity.get()
            p.wind = self.wind.get()
            p.update(820, 750)
            
            if p.life > 0:
                # Fade color towards background color
                display_color = interpolate_color(p.color, self.bg_color, p.life)
                
                # Draw glowing circles
                self.canvas.create_oval(
                    p.x - p.size, p.y - p.size,
                    p.x + p.size, p.y + p.size,
                    fill=display_color,
                    outline=""
                )
                active_particles.append(p)
                
        self.particles = active_particles
        
        # Call this loop again in ~16ms (60 FPS)
        self.root.after(16, self.run_loop)

if __name__ == "__main__":
    root = tk.Tk()
    
    # Modern style adjustments for Scale widgets
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("Horizontal.TScale", troughcolor="#1d2038", bordercolor="#121424", background="#00f0ff")
    
    app = NeonSandboxApp(root)
    root.mainloop()
