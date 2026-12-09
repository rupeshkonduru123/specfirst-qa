"""Generate the animated SpecFirst QA demo used in the README."""

from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 960, 540
BG = (13, 17, 23)
PANEL = (22, 27, 34)
BORDER = (48, 54, 61)
TEXT = (230, 237, 243)
MUTED = (139, 148, 158)
GREEN = (63, 185, 80)
RED = (248, 81, 73)
YELLOW = (210, 153, 34)
BLUE = (88, 166, 255)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]
BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for path in BOLD_PATHS if bold else FONT_PATHS:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def base(step: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((35, 35, WIDTH - 35, HEIGHT - 35), radius=18, fill=PANEL, outline=BORDER, width=2)
    for x, color in [(65, RED), (92, YELLOW), (119, GREEN)]:
        draw.ellipse((x, 58, x + 14, 72), fill=color)
    draw.text((155, 55), "SpecFirst QA demo", font=font(20, True), fill=TEXT)
    draw.text((WIDTH - 210, 58), step, font=font(16), fill=MUTED)
    draw.line((35, 92, WIDTH - 35, 92), fill=BORDER, width=2)
    return image, draw


def wrapped(draw: ImageDraw.ImageDraw, text: str, xy: tuple[int, int], width: int, size: int, fill=TEXT, bold=False, spacing=8) -> int:
    x, y = xy
    f = font(size, bold)
    for paragraph in text.split("\n"):
        for line in textwrap.wrap(paragraph, width=width) or [""]:
            draw.text((x, y), line, font=f, fill=fill)
            y += size + spacing
    return y


def score_bar(draw: ImageDraw.ImageDraw, score: float, color, y: int) -> None:
    draw.rounded_rectangle((75, y, 885, y + 24), radius=12, fill=(33, 38, 45))
    draw.rounded_rectangle((75, y, 75 + int(810 * score / 100), y + 24), radius=12, fill=color)


def frame_vague_input() -> Image.Image:
    image, draw = base("1 / 4")
    draw.text((75, 125), "A vague request to an AI agent", font=font(28, True), fill=TEXT)
    draw.rounded_rectangle((75, 185, 885, 320), radius=14, fill=(13, 17, 23), outline=BORDER, width=2)
    wrapped(draw, '"Build a simple, fast, robust churn dashboard ASAP. Make it user-friendly and handle the data properly."', (105, 215), 50, 25, BLUE)
    draw.text((75, 370), "$ specfirst --file task.md", font=font(24), fill=GREEN)
    draw.text((75, 435), "Before the agent starts building...", font=font(22), fill=MUTED)
    return image


def frame_vague_result() -> Image.Image:
    image, draw = base("2 / 4")
    draw.text((75, 120), "SpecFirst QA checks readiness", font=font(28, True), fill=TEXT)
    draw.text((75, 175), "Score: 8.6/100  (F)", font=font(34, True), fill=RED)
    score_bar(draw, 8.6, RED, 230)
    draw.text((75, 285), "Readiness: NOT READY", font=font(26, True), fill=RED)
    wrapped(draw, "Missing: domain rules, acceptance criteria,\nconstraints, edge cases, users, scope", (75, 345), 58, 23, TEXT)
    draw.text((75, 455), "The agent would have to guess.", font=font(22), fill=YELLOW)
    return image


def frame_questions() -> Image.Image:
    image, draw = base("3 / 4")
    draw.text((75, 120), "Ask the highest-value questions first", font=font(28, True), fill=TEXT)
    questions = [
        "1. What churn rule must never be violated?",
        "2. How will success be verified?",
        "3. What privacy and performance limits apply?",
        "4. What happens with missing or duplicate data?",
    ]
    y = 190
    for question in questions:
        draw.rounded_rectangle((75, y, 885, y + 58), radius=12, fill=(13, 17, 23), outline=BORDER, width=1)
        draw.text((100, y + 15), question, font=font(21), fill=TEXT)
        y += 76
    return image


def frame_complete() -> Image.Image:
    image, draw = base("4 / 4")
    draw.text((75, 120), "After clarification", font=font(28, True), fill=TEXT)
    wrapped(draw, "90-day churn rule • CSV schema • privacy limits\nedge cases • acceptance tests • clear scope", (75, 175), 58, 22, BLUE)
    draw.text((75, 270), "Score: 100/100  (A)", font=font(36, True), fill=GREEN)
    score_bar(draw, 100, GREEN, 330)
    draw.text((75, 390), "Readiness: READY", font=font(28, True), fill=GREEN)
    draw.text((75, 450), "Now the agent can build the right thing.", font=font(22), fill=TEXT)
    return image


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "assets" / "specfirst-demo.gif"
    output.parent.mkdir(parents=True, exist_ok=True)
    frames = [frame_vague_input(), frame_vague_result(), frame_questions(), frame_complete()]
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=[1800, 2200, 2600, 2600],
        loop=0,
        optimize=True,
    )
    print(output)


if __name__ == "__main__":
    main()
