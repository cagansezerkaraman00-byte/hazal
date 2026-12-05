import tkinter as tk
import math
import random

# ---------------------------------
# Pencere ayarları
# ---------------------------------
WIDTH = 1000
HEIGHT = 700
CENTER_X = WIDTH / 2
CENTER_Y = HEIGHT / 2
BG = "#05030a"

PARTICLE_COUNT = 650
STAR_POINTS = 5
OUTER_RADIUS = 185
INNER_RADIUS = 78

# Daha hızlı toparlanma
FORM_FORCE = 0.030
DAMPING = 0.86

# Daha güçlü patlama
EXPLOSION_MIN = 6.0
EXPLOSION_MAX = 11.0
EXPLOSION_DAMPING = 0.988

WAIT_FRAMES = 35
FRAME_DELAY = 16  # ~60 FPS

# Altın sarısı tonlar
PARTICLE_COLORS = [
    "#FFD700",  # gold
    "#FFC300",
    "#FFB000",
    "#E6B800",
    "#FFF2A8",
    "#FFDF66",
    "#F4C542"
]

# ---------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------
def create_star_vertices(cx, cy, outer_r, inner_r, points=5):
    vertices = []
    start_angle = -math.pi / 2
    step = math.pi / points

    for i in range(points * 2):
        radius = outer_r if i % 2 == 0 else inner_r
        angle = start_angle + i * step
        x = cx + math.cos(angle) * radius
        y = cy + math.sin(angle) * radius
        vertices.append((x, y))

    return vertices


def point_on_segment(a, b, t):
    x = a[0] + (b[0] - a[0]) * t
    y = a[1] + (b[1] - a[1]) * t
    return x, y


def generate_star_targets(vertices, count):
    """Parçacıkları yıldız kenarlarına daha dengeli dağıtır."""
    targets = []
    edge_count = len(vertices)

    per_edge = count // edge_count
    extra = count % edge_count

    for edge_index in range(edge_count):
        a = vertices[edge_index]
        b = vertices[(edge_index + 1) % edge_count]

        amount = per_edge + (1 if edge_index < extra else 0)

        for j in range(amount):
            if amount == 1:
                t = 0.5
            else:
                t = j / (amount - 1)
            x, y = point_on_segment(a, b, t)

            # Çok hafif rastgelelik: daha doğal ama şekli bozmayacak kadar
            x += random.uniform(-2.0, 2.0)
            y += random.uniform(-2.0, 2.0)
            targets.append((x, y))

    return targets


# ---------------------------------
# Parçacık sınıfı
# ---------------------------------
class Particle:
    def __init__(self, canvas, target):
        self.canvas = canvas

        self.x = CENTER_X + random.uniform(-10, 10)
        self.y = CENTER_Y + random.uniform(-10, 10)

        self.vx = random.uniform(-1.0, 1.0)
        self.vy = random.uniform(-1.0, 1.0)

        self.tx, self.ty = target

        self.radius = random.randint(2, 4)
        self.color = random.choice(PARTICLE_COLORS)
        self.life = 255

        self.state = "forming"

        self.id = canvas.create_oval(
            self.x - self.radius,
            self.y - self.radius,
            self.x + self.radius,
            self.y + self.radius,
            fill=self.color,
            outline=""
        )

    def update_forming(self):
        dx = self.tx - self.x
        dy = self.ty - self.y

        ax = dx * FORM_FORCE
        ay = dy * FORM_FORCE

        self.vx += ax
        self.vy += ay

        self.vx *= DAMPING
        self.vy *= DAMPING

        self.x += self.vx
        self.y += self.vy

    def explode(self):
        angle = math.atan2(self.y - CENTER_Y, self.x - CENTER_X)
        angle += random.uniform(-0.35, 0.35)

        speed = random.uniform(EXPLOSION_MIN, EXPLOSION_MAX)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

        self.state = "exploding"

    def update_exploding(self):
        # Patlama izi
        trail_r = max(1, self.radius - 1)
        self.canvas.create_oval(
            self.x - trail_r,
            self.y - trail_r,
            self.x + trail_r,
            self.y + trail_r,
            fill=self.color,
            outline="",
            stipple="gray50",
            tags="trail"
        )

        self.x += self.vx
        self.y += self.vy

        self.vx *= EXPLOSION_DAMPING
        self.vy *= EXPLOSION_DAMPING

        self.life -= 4

    def is_close_to_target(self):
        return math.hypot(self.tx - self.x, self.ty - self.y) < 9

    def is_alive(self):
        return self.life > 0

    def draw(self):
        self.canvas.coords(
            self.id,
            self.x - self.radius,
            self.y - self.radius,
            self.x + self.radius,
            self.y + self.radius
        )

        if self.life <= 0:
            self.canvas.itemconfigure(self.id, state="hidden")
        else:
            self.canvas.itemconfigure(self.id, state="normal")

    def delete(self):
        self.canvas.delete(self.id)


# ---------------------------------
# Ana simülasyon
# ---------------------------------
class StarSimulation:
    def __init__(self, root):
        self.root = root
        self.root.title("Altın Yıldız Parçacık Simülasyonu")

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG,
            highlightthickness=0
        )
        self.canvas.pack()

        self.phase = "forming"
        self.wait_counter = 0

        self.vertices = create_star_vertices(
            CENTER_X, CENTER_Y, OUTER_RADIUS, INNER_RADIUS, STAR_POINTS
        )

        self.particles = []
        self.setup_particles()

        self.info_text = self.canvas.create_text(
            20, 20,
            anchor="nw",
            fill="#fff4b0",
            font=("Arial", 14, "bold"),
            text="R = yeniden başlat"
        )

        self.canvas.bind_all("<KeyPress-r>", self.restart)
        self.canvas.focus_set()

        self.animate()

    def setup_particles(self):
        targets = generate_star_targets(self.vertices, PARTICLE_COUNT)
        self.particles = [Particle(self.canvas, t) for t in targets]

    def restart(self, event=None):
        self.canvas.delete("trail")

        for p in self.particles:
            p.delete()

        self.phase = "forming"
        self.wait_counter = 0
        self.setup_particles()

    def draw_center_glow(self):
        self.canvas.create_oval(
            CENTER_X - 10, CENTER_Y - 10,
            CENTER_X + 10, CENTER_Y + 10,
            fill="#8B6508", outline="", tags="glow"
        )
        self.canvas.create_oval(
            CENTER_X - 5, CENTER_Y - 5,
            CENTER_X + 5, CENTER_Y + 5,
            fill="#FFD700", outline="", tags="glow"
        )
        self.canvas.create_oval(
            CENTER_X - 2, CENTER_Y - 2,
            CENTER_X + 2, CENTER_Y + 2,
            fill="#FFF8DC", outline="", tags="glow"
        )

    def clear_glow(self):
        self.canvas.delete("glow")

    def fade_trails(self):
        self.canvas.delete("trail")

    def animate(self):
        self.fade_trails()
        self.clear_glow()
        self.draw_center_glow()

        if self.phase == "forming":
            close_count = 0

            for p in self.particles:
                p.update_forming()
                p.draw()
                if p.is_close_to_target():
                    close_count += 1

            if close_count > PARTICLE_COUNT * 0.87:
                self.wait_counter += 1
            else:
                self.wait_counter = 0

            if self.wait_counter >= WAIT_FRAMES:
                for p in self.particles:
                    p.explode()
                self.phase = "exploding"

        elif self.phase == "exploding":
            alive_count = 0

            for p in self.particles:
                p.update_exploding()
                p.draw()
                if p.is_alive():
                    alive_count += 1

            if alive_count == 0:
                self.restart()

        self.root.after(FRAME_DELAY, self.animate)


# ---------------------------------
# Çalıştırma
# ---------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = StarSimulation(root)
    root.mainloop()
    
