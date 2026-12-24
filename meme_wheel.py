"""
Meme Wheel -- a resizable, two-player PyGame prototype.

Run:
    python -m pip install pygame
    python meme_wheel.py

Controls:
    Click SPIN, then guess one consonant using the keyboard.
    Buy a vowel for $250 whenever you have enough cash.
    Click SOLVE or press ENTER to type a solution; ENTER submits.
    BACKSPACE edits a solution; ESC cancels it.
    After a puzzle ends, R starts a new puzzle. During play, R guesses R.
    NEW PUZZLE or Ctrl+R starts a new puzzle at any time.

Players have separate banks. Missed letters, incorrect solutions, LOSE TURN,
and BANKRUPT pass play to the other player. BANKRUPT clears only the active
player's bank. A new puzzle resets both banks.
The board wraps only between words and scales tiles to keep whole words visible.
"""

import math
import random

import pygame


WIDTH, HEIGHT = 1280, 960
BG = (14, 18, 31)
PANEL = (25, 32, 51)
PANEL_LIGHT = (36, 46, 70)
WHITE = (244, 246, 250)
MUTED = (157, 170, 194)
GOLD = (255, 196, 71)
CYAN = (80, 218, 226)
PINK = (242, 104, 157)
GREEN = (111, 220, 153)

PHRASES = [
    ("ALL YOUR BASE ARE BELONG TO US", "GAMING"),
    ("THE CAKE IS A LIE", "GAMING"),
    ("DO A BARREL ROLL", "GAMING"),
    ("LEEROY JENKINS", "GAMING"),
    ("I CAN HAS CHEEZBURGER", "INTERNET MEME"),
    ("EPIC FAIL", "INTERNET MEME"),
    ("OVER NINE THOUSAND", "ANIME"),
    ("THE SYSTEM IS DOWN", "INTERNET VIDEO"),
    ("NUMA NUMA", "INTERNET VIDEO"),
    ("CHARLIE BIT MY FINGER", "INTERNET VIDEO"),
    ("DOUBLE RAINBOW ALL THE WAY", "INTERNET VIDEO"),
    ("AIN'T NOBODY GOT TIME FOR THAT", "VIRAL VIDEO"),
    ("WHAT DOES THE FOX SAY", "MUSIC"),
    ("PARTY ROCK ANTHEM", "MUSIC"),
    ("CALL ME MAYBE", "MUSIC"),
    ("HARLEM SHAKE", "MUSIC"),
    ("TROLLFACE", "INTERNET MEME"),
    ("SUCCESS KID", "INTERNET MEME"),
    ("BAD LUCK BRIAN", "INTERNET MEME"),
    ("DOGE", "INTERNET MEME"),
    ("YOLO", "SLANG"),
    ("HIDE YOUR KIDS HIDE YOUR WIFE", "VIRAL VIDEO"),
    ("AIN'T NOBODY GOT TIME FOR THAT", "VIRAL VIDEO"),
    ("WAZZUP", "CATCHPHRASE"),
    ("I LIKE TURTLES", "VIRAL VIDEO"),
    ("FRIDAY FRIDAY GOTTA GET DOWN", "MUSIC"),
    ("NYAN CAT", "INTERNET MEME"),
    ("GANGNAM STYLE", "MUSIC"),
    ("IM THE VIDEO GAME BOY", "GAME GRUMPS"),
    ("THAT'S WHAT SHE SAID", "CATCHPHRASE"),
    ("I'M FIRIN MAH LAZOR", "INTERNET MEME"),
    ("LEAVE BRITNEY ALONE", "VIRAL VIDEO"),
    ("CHOCOLATE RAIN", "INTERNET VIDEO"),
    ("SHOES SHOES SHOES", "INTERNET VIDEO"),
    ("THIS IS SPARTA", "MOVIE MEME"),
    ("ONE DOES NOT SIMPLY WALK INTO MORDOR", "MOVIE MEME"),
    ("WINTER IS COMING", "TV MEME"),
    ("SCUMBAG STEVE", "INTERNET MEME"),
    ("PHILOSORAPTOR", "INTERNET MEME"),
    ("FOREVER ALONE", "INTERNET MEME"),
    ("ME GUSTA", "INTERNET MEME"),
    ("Y U NO", "INTERNET MEME"),
    ("ANCIENT ALIENS", "INTERNET MEME"),
    ("IMMA FIRING MAH LAZOR", "INTERNET MEME"),
    ("WHAT ARE THOSE", "VIRAL VIDEO"),
    ("CASH ME OUTSIDE", "VIRAL VIDEO"),
    ("ROAD WORK AHEAD", "VINE"),
    ("LOOK AT ALL THOSE CHICKENS", "VINE"),
    ("JOHN CENA", "WRESTLING MEME"),
    ("SURPRISE MOTHERFUCKER", "TV MEME"),
    ("WHY ARE YOU RUNNING", "VIRAL VIDEO"),
    ("I COULD HAVE DROPPED MY CROISSANT", "VINE"),
    ("WHAT THE FUCK IS UP KYLE", "VINE"),
    ("IT IS WEDNESDAY MY DUDES", "INTERNET MEME"),
    ("SMASH THAT LIKE BUTTON", "YOUTUBE"),
    ("BUT CAN IT RUN CRYSIS", "GAMING"),
    ("PRESS F TO PAY RESPECTS", "GAMING"),
    ("DO YOU GUYS NOT HAVE PHONES", "GAMING"),
    ("FREEMAN YOU FOOL", "GAMING"),
    ("ALL YOUR BASE", "GAMING"),
    ("STONKS", "INTERNET MEME"),
    ("TASK FAILED SUCCESSFULLY", "INTERNET MEME"),
    ("EMOTIONAL DAMAGE", "VIRAL VIDEO"),
    ("LET HIM COOK", "SLANG"),
    ("IT'S FREE REAL ESTATE", "VIRAL VIDEO"),
]

WEDGES = [
    100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 750, 900,
    100, 200, 300, 500, "LOSE TURN", "BANKRUPT",
]
WEDGE_COLORS = [
    (51, 111, 160), (57, 142, 145), (102, 117, 181), (174, 99, 145),
    (194, 118, 65), (157, 133, 67), (71, 142, 104), (105, 91, 157),
]
SPIN_RECT = pygame.Rect(105, 610, 150, 43)
SOLVE_RECT = pygame.Rect(270, 610, 150, 43)
NEW_RECT = pygame.Rect(435, 610, 150, 43)
BOARD_RECT = pygame.Rect(675, 250, 540, 335)


def font(size, bold=False):
    return pygame.font.SysFont("arial", size, bold=bold)


def draw_text(surface, text, size, color, center, max_width=None, bold=False):
    image = font(size, bold).render(text, True, color)
    if max_width and image.get_width() > max_width:
        ratio = max_width / image.get_width()
        image = pygame.transform.smoothscale(
            image, (max_width, max(1, round(image.get_height() * ratio)))
        )
    rect = image.get_rect(center=center)
    surface.blit(image, rect)
    return rect


def draw_button(surface, rect, label, enabled=True, accent=CYAN):
    pygame.draw.rect(
        surface, PANEL_LIGHT if enabled else (42, 46, 58), rect, border_radius=12
    )
    pygame.draw.rect(
        surface, accent if enabled else (75, 82, 98), rect, 2, border_radius=12
    )
    draw_text(
        surface, label, 23, WHITE if enabled else MUTED, rect.center,
        max_width=rect.width - 12, bold=True,
    )


class MemeWheel:
    def __init__(self):
        self.phrase, self.category = random.choice(PHRASES)
        self.phrase = self.phrase.strip().upper()
        self.guessed = set()
        self.banks = [0, 0]
        self.active_player = 0
        self.round_cash = 0
        self.angle = 0.0
        self.spin_start = 0.0
        self.spin_target = 0.0
        self.spin_started_at = 0
        self.spin_duration = 0
        self.spinning = False
        self.has_spun = False
        self.solve_mode = False
        self.solve_text = ""
        self.message = "Player 1: spin the wheel to get started."
        self.game_over = False
        self.last_result = None

    @property
    def cash(self):
        return self.banks[self.active_player]

    @cash.setter
    def cash(self, value):
        self.banks[self.active_player] = value

    def notify(self, message):
        self.message = message

    def pass_turn(self, reason):
        self.active_player = 1 - self.active_player
        self.has_spun = False
        self.round_cash = 0
        self.solve_mode = False
        self.solve_text = ""
        self.notify(f"{reason} Player {self.active_player + 1}'s turn.")

    def start_spin(self):
        if self.spinning or self.solve_mode or self.game_over:
            return
        self.has_spun = False
        self.round_cash = 0
        self.spinning = True
        self.spin_started_at = pygame.time.get_ticks()
        self.spin_duration = random.randint(2600, 3600)
        self.spin_start = self.angle
        index = random.randrange(len(WEDGES))
        step = 360 / len(WEDGES)
        # Drawing starts at -90 degrees; negate the wedge center to align it.
        target_mod = (-(index + 0.5) * step) % 360
        delta = (target_mod - self.angle % 360) % 360
        self.spin_target = self.angle + 360 * random.randint(5, 7) + delta
        self.last_result = index
        self.notify("The wheel is spinning...")

    def update(self):
        if not self.spinning:
            return
        elapsed = pygame.time.get_ticks() - self.spin_started_at
        t = min(1.0, elapsed / self.spin_duration)
        eased = 1 - (1 - t) ** 4
        self.angle = self.spin_start + (self.spin_target - self.spin_start) * eased
        if t >= 1:
            self.spinning = False
            result = WEDGES[self.last_result]
            if result == "BANKRUPT":
                self.cash = 0
                self.pass_turn("BANKRUPT!")
            elif result == "LOSE TURN":
                self.pass_turn("LOSE TURN!")
            else:
                self.has_spun = True
                self.round_cash = result
                self.notify(f"${result} per consonant. Pick a letter.")

    def guess(self, letter):
        if self.spinning or self.solve_mode or self.game_over:
            return
        letter = letter.upper()
        if len(letter) != 1 or letter not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            return
        if letter in self.guessed:
            self.notify(f"{letter} has already been guessed.")
            return
        if letter in "AEIOU":
            if self.cash < 250:
                self.notify("You need $250 to buy a vowel.")
                return
            self.cash -= 250
        else:
            if not self.has_spun:
                self.notify("Spin before guessing a consonant.")
                return
            self.has_spun = False
        self.guessed.add(letter)
        count = self.phrase.count(letter)
        if not count:
            cost = " (-$250)" if letter in "AEIOU" else ""
            self.pass_turn(f"No {letter}s.{cost}")
        elif letter in "AEIOU":
            self.notify(f"{letter}: {count} found. (-$250)")
        else:
            earned = count * self.round_cash
            self.cash += earned
            self.round_cash = 0
            self.notify(f"{count} x {letter}: earned ${earned:,}. Spin again.")
        self.check_solved()

    def check_solved(self):
        letters = {c for c in self.phrase if c.isalpha()}
        if letters.issubset(self.guessed):
            self.finish_puzzle()

    def finish_puzzle(self):
        self.game_over = True
        self.solve_mode = False
        self.has_spun = False
        self.round_cash = 0
        self.notify(f"Player {self.active_player + 1} solved the puzzle!")

    def start_solve(self):
        if self.spinning or self.solve_mode or self.game_over:
            return
        self.solve_mode = True
        self.solve_text = ""
        self.notify("Type your answer, then press ENTER. ESC cancels.")

    def submit_solve(self):
        if not self.solve_mode or self.game_over:
            return
        if self.solve_text.strip().upper() == self.phrase:
            self.finish_puzzle()
        else:
            self.pass_turn("Incorrect solution.")

    def new_game(self):
        self.__init__()


def wrap_phrase(phrase, columns):
    lines = []
    current = ""
    for word in phrase.split():
        if current and len(current) + 1 + len(word) <= columns:
            current += " " + word
            continue
        if current:
            lines.append(current)
            current = ""
        current = word
    if current:
        lines.append(current)
    return lines


def board_layout(phrase, area):
    words = phrase.split()
    if not words:
        return [], 1, 1, 0
    best = None
    # Keep words intact while fitting tiles in both board dimensions.
    for columns in range(max(map(len, words)), len(phrase) + 1):
        lines = wrap_phrase(phrase, columns)
        longest = max(map(len, lines))
        unit = min(
            54.0, area.width / longest, area.height / (len(lines) * 1.4)
        )
        if best is None or unit > best[0]:
            best = (unit, lines)
    unit, lines = best
    gap = unit * 0.13
    return lines, unit - gap, unit * 1.4 - gap, gap


def draw_board(surface, game):
    lines, cell_w, cell_h, gap = board_layout(game.phrase, BOARD_RECT)
    total_h = len(lines) * (cell_h + gap) - gap
    y = BOARD_RECT.y + (BOARD_RECT.height - total_h) / 2
    old_clip = surface.get_clip()
    surface.set_clip(BOARD_RECT)
    for line in lines:
        line_w = len(line) * (cell_w + gap) - gap
        x = BOARD_RECT.x + (BOARD_RECT.width - line_w) / 2
        for ch in line:
            if ch != " ":
                rect = pygame.Rect(round(x), round(y), int(cell_w), int(cell_h))
                pygame.draw.rect(surface, (226, 231, 239), rect, border_radius=5)
                pygame.draw.rect(surface, (185, 194, 210), rect, 2, border_radius=5)
                if not ch.isalpha() or ch in game.guessed or game.game_over:
                    draw_text(
                        surface, ch, max(1, int(cell_h * 0.76)), (24, 31, 48),
                        rect.center, max_width=max(1, rect.width - 4), bold=True,
                    )
            x += cell_w + gap
        y += cell_h + gap
    surface.set_clip(old_clip)


def draw_wheel(surface, game):
    cx, cy, radius = 340, 390, 215
    step = 360 / len(WEDGES)
    for i, value in enumerate(WEDGES):
        start = math.radians(i * step - 90 + game.angle)
        end = math.radians((i + 1) * step - 90 + game.angle)
        points = [(cx, cy)]
        for j in range(13):
            a = start + (end - start) * j / 12
            points.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
        pygame.draw.polygon(surface, WEDGE_COLORS[i % len(WEDGE_COLORS)], points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        mid = (start + end) / 2
        label = str(value)
        image = font(13 if len(label) > 6 else 19, True).render(label, True, WHITE)
        image = pygame.transform.rotate(image, -math.degrees(mid) + 90)
        position = (
            cx + radius * 0.70 * math.cos(mid),
            cy + radius * 0.70 * math.sin(mid),
        )
        surface.blit(image, image.get_rect(center=position))
    pygame.draw.circle(surface, BG, (cx, cy), 53)
    pygame.draw.circle(surface, GOLD, (cx, cy), 53, 5)
    draw_text(surface, "SPIN", 32, WHITE, (cx, cy), bold=True)
    pygame.draw.circle(surface, WHITE, (cx, cy), radius, 4)
    pygame.draw.polygon(
        surface, GOLD,
        [(cx, cy - radius + 8), (cx - 19, cy - radius - 24),
         (cx + 19, cy - radius - 24)],
    )


def draw_game(surface, game):
    surface.fill(BG)
    draw_text(surface, "MEME WHEEL", 48, WHITE, (640, 54), bold=True)
    draw_text(surface, "THE INTERNET NOSTALGIA EDITION", 18, CYAN, (640, 91))
    pygame.draw.rect(surface, PANEL, (45, 135, 590, 535), border_radius=22)
    pygame.draw.rect(surface, PANEL, (655, 135, 580, 535), border_radius=22)
    draw_text(surface, "WHEEL", 18, MUTED, (120, 170))
    draw_wheel(surface, game)
    draw_text(
        surface, f"CATEGORY: {game.category}", 25, GOLD, (945, 190),
        max_width=540, bold=True,
    )
    draw_board(surface, game)
    draw_text(
        surface, "GUESSED: " + (" ".join(sorted(game.guessed)) or "-"),
        18, MUTED, (945, 630), max_width=540,
    )
    can_act = not game.spinning and not game.solve_mode and not game.game_over
    draw_button(surface, SPIN_RECT, "SPIN", can_act)
    draw_button(surface, SOLVE_RECT, "SOLVE", can_act, GOLD)
    draw_button(surface, NEW_RECT, "NEW PUZZLE", True, PINK)

    for player in range(2):
        rect = pygame.Rect(45 + player * 605, 690, 585, 75)
        pygame.draw.rect(surface, PANEL_LIGHT, rect, border_radius=15)
        active = player == game.active_player
        if active:
            pygame.draw.rect(surface, CYAN, rect, 3, border_radius=15)
        label = f"PLAYER {player + 1}  ${game.banks[player]:,}"
        if active:
            label += "  (ACTIVE)"
        draw_text(surface, label, 28, GREEN, rect.center, max_width=555, bold=True)
    draw_text(
        surface, game.message, 25, WHITE, (640, 805), max_width=1190, bold=True
    )
    value = f"${game.round_cash:,}" if game.has_spun else "-"
    draw_text(surface, f"SPIN VALUE: {value}", 23, GOLD, (640, 850))
    draw_text(
        surface, "Spin for a consonant | Vowels cost $250 | ENTER to solve",
        18, MUTED, (640, 893), max_width=1190,
    )
    draw_text(
        surface, "Ctrl+R or NEW PUZZLE resets both banks", 18, MUTED, (640, 925)
    )

    if game.solve_mode:
        overlay = pygame.Rect(230, 300, 820, 170)
        pygame.draw.rect(surface, BG, overlay, border_radius=18)
        pygame.draw.rect(surface, GOLD, overlay, 2, border_radius=18)
        draw_text(surface, "SOLVE THE PUZZLE", 32, GOLD, (640, 337), bold=True)
        draw_text(
            surface, game.solve_text[-42:] or "Type your answer...", 25,
            WHITE, (640, 405), max_width=780, bold=True,
        )
        draw_text(surface, "ENTER to submit | ESC to cancel", 18, MUTED, (640, 445))
    if game.game_over:
        overlay = pygame.Rect(280, 290, 720, 180)
        pygame.draw.rect(surface, BG, overlay, border_radius=20)
        pygame.draw.rect(surface, GREEN, overlay, 3, border_radius=20)
        draw_text(
            surface, f"PLAYER {game.active_player + 1} SOLVED IT!", 40,
            GREEN, (640, 335), max_width=680, bold=True,
        )
        draw_text(surface, game.phrase, 25, WHITE, (640, 390), max_width=680)
        draw_text(
            surface, "Press R or NEW PUZZLE to play again", 18,
            MUTED, (640, 440),
        )


def handle_key(game, event):
    if event.key == pygame.K_r and (game.game_over or event.mod & pygame.KMOD_CTRL):
        game.new_game()
    elif game.solve_mode:
        if event.key == pygame.K_ESCAPE:
            game.solve_mode = False
            game.notify("Solution cancelled. Continue your turn.")
        elif event.key == pygame.K_RETURN:
            game.submit_solve()
        elif event.key == pygame.K_BACKSPACE:
            game.solve_text = game.solve_text[:-1]
        elif event.unicode and event.unicode.isprintable():
            if len(game.solve_text) < max(60, len(game.phrase)):
                game.solve_text += event.unicode.upper()
    elif event.key == pygame.K_RETURN:
        game.start_solve()
    elif event.unicode:
        game.guess(event.unicode)


def viewport(window_size):
    scale = min(window_size[0] / WIDTH, window_size[1] / HEIGHT)
    size = (max(1, round(WIDTH * scale)), max(1, round(HEIGHT * scale)))
    return pygame.Rect(
        (window_size[0] - size[0]) // 2,
        (window_size[1] - size[1]) // 2,
        *size,
    )


def logical_position(position, view):
    if not view.collidepoint(position):
        return None
    return (
        (position[0] - view.x) * WIDTH / view.width,
        (position[1] - view.y) * HEIGHT / view.height,
    )


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Meme Wheel")
    canvas = pygame.Surface((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    game = MemeWheel()
    running = True
    try:
        while running:
            game.update()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    screen = pygame.display.set_mode(
                        (max(1, event.w), max(1, event.h)), pygame.RESIZABLE
                    )
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    position = logical_position(event.pos, viewport(screen.get_size()))
                    if position is not None:
                        if NEW_RECT.collidepoint(position):
                            game.new_game()
                        elif SPIN_RECT.collidepoint(position):
                            game.start_spin()
                        elif SOLVE_RECT.collidepoint(position):
                            game.start_solve()
                elif event.type == pygame.KEYDOWN:
                    handle_key(game, event)
            if not running:
                break
            draw_game(canvas, game)
            view = viewport(screen.get_size())
            screen.fill(BG)
            screen.blit(pygame.transform.smoothscale(canvas, view.size), view)
            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
