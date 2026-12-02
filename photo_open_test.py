from pathlib import Path
from PIL import Image
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM

LOGO_PATH = Path(__file__).parent / "logo" / "ife-screenshot-tool-logo.svg"
PNG_PATH = LOGO_PATH.with_suffix(".png")

drawing = svg2rlg(str(LOGO_PATH))
renderPM.drawToFile(drawing, str(PNG_PATH), fmt="PNG")

with Image.open(PNG_PATH) as im:
    im.show()
