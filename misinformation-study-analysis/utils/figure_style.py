"""Shared publication styling and exact-width exports for Figures 7.7 and 7.8."""
from pathlib import Path
import warnings
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
BLUE = '#0072B2'
ORANGE = '#E69F00'


def publication_style():
    for path in (ROOT / 'assets' / 'fonts').glob('NotoSans*.ttf'):
        font_manager.fontManager.addfont(str(path))
    available = any(f.name == 'Noto Sans' for f in font_manager.fontManager.ttflist)
    if not available:
        warnings.warn('Noto Sans unavailable: preview uses DejaVu Sans. Place '
                      'NotoSans-Regular.ttf in assets/fonts and rerun for final typography.')
    return {
        'font.family': ['Noto Sans', 'DejaVu Sans'] if available else ['DejaVu Sans'],
        'font.size': 9, 'axes.titlesize': 10, 'axes.labelsize': 9,
        'xtick.labelsize': 9, 'ytick.labelsize': 9, 'legend.fontsize': 9,
        'text.color': '#222222', 'axes.labelcolor': '#222222',
        'xtick.color': '#222222', 'ytick.color': '#222222',
        'figure.facecolor': 'white', 'axes.facecolor': 'white',
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.edgecolor': '#999999', 'axes.linewidth': 0.6,
        'pdf.fonttype': 42, 'svg.fonttype': 'path',
    }


def export_figure(fig, stem):
    # Do not use bbox_inches='tight': preserve the requested 152 mm canvas width.
    for extension in ('png', 'pdf', 'svg'):
        target = ROOT / f'{stem}.{extension}'
        try:
            fig.savefig(target, dpi=300, facecolor='white')
        except PermissionError:
            target = ROOT / f'{stem}-updated.{extension}'
            warnings.warn(f'Original export is locked; saving to {target.name}')
            fig.savefig(target, dpi=300, facecolor='white')
