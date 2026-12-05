import tkinter as tk
import math
import random

WIDTH = 900
HEIGHT = 600

root = tk.Tk()
root.title("Patlayan Sarı Yıldız")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()

cx = WIDTH // 2
cy = HEIGHT // 2

particles = []
state = "build"
timer = 0


def star_points(cx, cy, outer_r, inner_r):
    points = []

    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = outer_r if i % 2 == 0 else inner_r

        x = cx + math.cos(angle) * r
        y = cy + math.sin(angle) * r

        points.append(x)
        points.append(y)

    return points


def create_explosion():
    global particles
    particles = []

    for i in range(220):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 9)

        particles.append({
            "x": cx,
            "y": cy,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(35, 75),
            "size": random.uniform(1.5, 4)
        })


def animate():
    global state, timer, particles

    canvas.delete("all")

    # yıldız oluşma aşaması
    if state == "build":
        outer = 20 + timer * 2.2
        inner = outer * 0.42

        # sarı ışık halkası
        canvas.create_oval(
            cx - outer * 1.7,
            cy - outer * 1.7,
            cx + outer * 1.7,
            cy + outer * 1.7,
            outline="#332200",
            width=10
        )

        # ORTASI BOŞ yıldız
        canvas.create_polygon(
            star_points(cx, cy, outer, inner),
            outline="yellow",
            fill="",
            width=4
        )

        # en ortadaki sarı nokta
        canvas.create_oval(
            cx - 5, cy - 5,
            cx + 5, cy + 5,
            fill="yellow",
            outline="gold"
        )

        timer += 1

        if timer > 35:
            create_explosion()
            state = "explode"
            timer = 0

    # patlama aşaması
    elif state == "explode":
        alive = []

        for p in particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]

            p["vx"] *= 0.96
            p["vy"] *= 0.96

            p["life"] -= 1

            if p["life"] > 0:
                alive.append(p)

                color = random.choice(["yellow", "gold", "orange", "white"])

                canvas.create_oval(
                    p["x"] - p["size"],
                    p["y"] - p["size"],
                    p["x"] + p["size"],
                    p["y"] + p["size"],
                    fill=color,
                    outline=""
                )

        particles = alive

        # merkezde kısa süre kalan sarı nokta
        canvas.create_oval(
            cx - 4, cy - 4,
            cx + 4, cy + 4,
            fill="yellow",
            outline=""
        )

        if len(particles) == 0:
            state = "build"
            timer = 0

    root.after(30, animate)


animate()
root.mainloop()
