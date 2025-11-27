"""
Font Configuration for PDF Generation

Configures Chinese fonts (SimHei) for ReportLab.
Note: ReportLab requires TTF format, not OTF.
"""

import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Font directory
FONT_DIR = os.path.join(os.path.dirname(__file__), 'fonts')

# Font file paths (using SimHei which is TTF format)
FONT_REGULAR = os.path.join(FONT_DIR, 'SimHei.ttf')
FONT_BOLD = os.path.join(FONT_DIR, 'SimHei.ttf')  # Using same font for bold

# Font names used in PDF
FONT_NAME_REGULAR = 'SimHei'
FONT_NAME_BOLD = 'SimHei'


def register_fonts():
    """
    Register Chinese fonts for ReportLab.

    Raises:
        FileNotFoundError: If font files are not found
    """
    if not os.path.exists(FONT_REGULAR):
        raise FileNotFoundError(
            f"Font file not found: {FONT_REGULAR}\n"
            "Please download SimHei.ttf and place it in the fonts directory"
        )

    # Register font (only once needed since regular and bold use same file)
    pdfmetrics.registerFont(TTFont(FONT_NAME_REGULAR, FONT_REGULAR))

    print(f"Font registered successfully: {FONT_NAME_REGULAR}")


# Auto-register fonts on import
try:
    register_fonts()
except Exception as e:
    print(f"Warning: Failed to register fonts: {e}")
