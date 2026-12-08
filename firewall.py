import pygame
import heapq
import random
import math

N, CS, HUD = 9, 64, 90
W, H = N * CS, N * CS + HUD
DIRS = [(a, b) for a in (1, 0, -1) for b in (0, -1, 1) if (a, b) != (0, 0)]

def inb(r, c):
    return 0 <= r < N and 0 <= c < N

def moves(w, m):
    valid = []
    for a, b in DIRS:
        nr, nc = m[0] + a, m[1] + b
        if inb(nr, nc) and (nr, nc) not in w:
            if not ((m[0] + a, m[1]) in w and (m[0], m[1] + b) in w):
                valid.append((nr, nc))
    return valid

def places(w, m, last):
    rows = range(m[0], min(m[0] + 3, 8))
    cols = range(max(0, m[1] - 2), min(N, m[1] + 3))
    return [(r, c) for r in rows for c in cols if (r, c) not in w and (r, c) != m and r != last]

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        cells = random.sample([(r, c) for r in range(1, 8) for c in range(N)], 9)
        self.walls = set(cells[:6])
        self.boost = set(cells[6:])
        self.mal = (0, 4)
        self.last = -1
        self.turn = 'F'
        self.left = 1
        self.winner = None

    def place(self, r, c):
        if not inb(r, c) or r == 8 or r == self.last or (r, c) in self.walls or (r, c) == self.mal:
            return False
        self.walls.add((r, c))
        self.last = r
        self.turn = 'M'
        self.left = 1
        if astar(self.walls, self.mal) == 99:
            self.winner = 'FIREWALL'
        return True

    def step(self, q):
        self.mal = q
        self.left -= 1
        if q in self.boost:
            self.boost.discard(q)
            self.left += 1
        if q[0] == 8:
            self.winner = 'MALWARE'
        elif self.left == 0:
            self.turn = 'F'

def astar(w, start):
    pq = [(8 - start[0], 0, start)]
    g = {start: 0}
    while pq:
        f, d, p = heapq.heappop(pq)
        if p[0] == 8:
            return d
        if d > g[p]:
            continue
        for q in moves(w, p):
            if d + 1 < g.get(q, 99):
                g[q] = d + 1
                heapq.heappush(pq, (d + 1 + (8 - q[0]), d + 1, q))
    return 99

def evaluate(w, m, boost):
    p = astar(w, m)
    if p == 99:
        return 1000
    open_n = len(moves(w, m))
    bonus = 10 if any((m[0] + a, m[1] + b) in boost for a, b in DIRS) else 0
    return p * 15 - open_n * 6 - bonus

def minimax(w, m, d, a, b, mal_turn, last, boost):
    if m[0] == 8:
        return -1000 - d
    if d == 0:
        return evaluate(w, m, boost)
    if mal_turn:
        best = 1e9
        for q in moves(w, m):
            best = min(best, minimax(w, q, d - 1, a, b, False, last, boost))
            b = min(b, best)
            if b <= a:
                break
        return best if best < 1e9 else 1000
    best = -1e9
    for p in places(w, m, last):
        w2 = w | {p}
        v = 1000 if astar(w2, m) == 99 else minimax(w2, m, d - 1, a, b, True, p[0], boost)
        best = max(best, v)
        a = max(a, best)
        if b <= a:
            break
    return best if best > -1e9 else evaluate(w, m, boost)

def best_malware(w, m, last, boost):
    return min(moves(w, m), key=lambda q: minimax(w, q, 2, -1e9, 1e9, False, last, boost))

def best_wall(w, m, last, boost):
    cand = places(w, m, last)
    if not cand:
        cand = [(r, c) for r in range(8) for c in range(N) if r != last and (r, c) not in w and (r, c) != m]
    return max(cand, key=lambda p: 1000 if astar(w | {p}, m) == 99 else minimax(w | {p}, m, 2, -1e9, 1e9, True, p[0], boost))

def hexagon(cx, cy, R):
    return [(cx + R * math.cos(math.radians(60 * k + 30)), cy + R * math.sin(math.radians(60 * k + 30))) for k in range(6)]

def draw_shield(s, cx, cy):
    pygame.draw.polygon(s, (0, 90, 130), hexagon(cx, cy, 29))
    pygame.draw.polygon(s, (0, 200, 240), hexagon(cx, cy, 25))
    pygame.draw.polygon(s, (0, 120, 170), hexagon(cx, cy, 17), 2)
    pygame.draw.lines(s, (170, 255, 255), False, hexagon(cx, cy, 25)[2:5], 2)
    for p in hexagon(cx, cy, 17)[::2]:
        pygame.draw.line(s, (0, 120, 170), (cx, cy), p, 2)
    for p in hexagon(cx, cy, 21):
        pygame.draw.circle(s, (210, 255, 255), p, 2)
    pygame.draw.circle(s, (210, 255, 255), (cx, cy), 4)

def draw_virus(s, cx, cy, t):
    pygame.draw.circle(s, (150, 0, 35), (cx, cy), int(28 + 3 * math.sin(t / 180)), 2)
    for k in range(8):
        a = math.radians(45 * k)
        pts = [
            (cx + 11 * math.cos(a), cy + 11 * math.sin(a)),
            (cx + 20 * math.cos(a), cy + 20 * math.sin(a)),
            (cx + 26 * math.cos(a + 0.35), cy + 26 * math.sin(a + 0.35))
        ]
        pygame.draw.lines(s, (255, 50, 80), False, pts, 3)
    pygame.draw.circle(s, (110, 0, 25), (cx, cy), 16)
    pygame.draw.circle(s, (235, 25, 60), (cx, cy), 12)
    for dx in (-5, 5):
        pygame.draw.circle(s, (255, 235, 120), (cx + dx, cy - 2), 4)
        pygame.draw.circle(s, (30, 0, 0), (cx + dx, cy - 2), 2)

def draw(scr, g, mode, font, t):
    scr.fill((8, 10, 20))
    for r in range(N):
        for c in range(N):
            rect = pygame.Rect(c * CS, r * CS, CS, CS)
            if r == 8:
                pygame.draw.rect(scr, (6, 70, 48), rect.inflate(-4, -4), border_radius=6)
                pygame.draw.line(scr, (4, 40, 30), (rect.x + 28, rect.centery), (rect.right - 8, rect.centery), 2)
                for i, dy in enumerate((-9, 9)):
                    on = (t // 300 + c + i) % 2
                    col = (60, 255, 120) if on else (10, 90, 50)
                    pygame.draw.circle(scr, col, (rect.x + 14, rect.centery + dy), 4)
            else:
                bg = (48, 14, 26) if r == g.last else (14, 20, 38)
                pygame.draw.rect(scr, bg, rect.inflate(-2, -2))
            if (r, c) in g.boost:
                k = 2 * math.sin(t / 200)
                for rad, col in ((18 + k, (60, 10, 90)), (12 + k, (130, 40, 200)), (6, (225, 160, 255))):
                    pygame.draw.circle(scr, col, rect.center, int(rad))
            if (r, c) in g.walls:
                draw_shield(scr, *rect.center)
    draw_virus(scr, g.mal[1] * CS + CS // 2, g.mal[0] * CS + CS // 2, t)
    pygame.draw.rect(scr, (12, 16, 30), (0, N * CS, W, HUD))
    if g.winner:
        st = "MALWARE BREACHED THE CORE!" if g.winner == 'MALWARE' else "MALWARE CONTAINED - FIREWALL WINS!"
    elif g.turn == 'F':
        st = "Your turn: click a cell" if mode == 0 else "AI Firewall thinking..."
    else:
        st = f"Malware moving ({g.left} left)"
    lines = [
        f"STATUS: {st}",
        f"[M] Mode: {'AI vs AI' if mode else 'Human vs AI'}    [R] Reset",
        f"Blocked rows: {g.last if g.last >= 0 else '-'} (last wall) & 8 (core)"
    ]
    for i, ln in enumerate(lines):
        scr.blit(font.render(ln, True, (0, 255, 200)), (10, N * CS + 10 + 25 * i))

def main():
    pygame.init()
    scr = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Cyber-Firewall: Packet Interceptor")
    font = pygame.font.SysFont("consolas,couriernew,monospace", 15)
    clk = pygame.time.Clock()
    g = Game()
    mode = 0
    last_t = 0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                g.reset()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_m:
                mode ^= 1
                g.reset()
            if e.type == pygame.MOUSEBUTTONDOWN and mode == 0 and g.turn == 'F' and not g.winner:
                g.place(e.pos[1] // CS, e.pos[0] // CS)
        draw(scr, g, mode, font, pygame.time.get_ticks())
        pygame.display.flip()
        now = pygame.time.get_ticks()
        if not g.winner and not (mode == 0 and g.turn == 'F') and now - last_t > 400:
            if g.turn == 'F':
                g.place(*best_wall(g.walls, g.mal, g.last, g.boost))
            else:
                g.step(best_malware(g.walls, g.mal, g.last, g.boost))
            last_t = now
        clk.tick(30)

if __name__ == "__main__":
    main()
