"""Interactive pictures for the lesson notebooks ("See it" cells).

These use scipy as the engine, so they work before you write any code.
They show behaviour, not implementations.
"""

from __future__ import annotations

import contextlib
import io
import math
import traceback
import warnings

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.transform import Rotation as Rot

_COLORS = ["tab:red", "tab:green", "tab:blue"]


def _A_rotvec(v):
    return Rot.from_rotvec(v).as_matrix().T


def draw_frames(ax, A, label="B", show_ref=True, axis=None):
    """Draw frame N (grey) and frame B. Rows of A_BN are the B axes in N."""
    ax.cla()
    if show_ref:
        for i in range(3):
            ax.quiver(0, 0, 0, *np.eye(3)[i], color="0.6", lw=1, ls="--",
                      arrow_length_ratio=0.08)
            ax.text(*(1.04 * np.eye(3)[i]), f"n{i + 1}", color="0.4", fontsize=9,
                    ha="right", va="top")
    for i in range(3):
        ax.quiver(0, 0, 0, *A[i], color=_COLORS[i], lw=2.5, arrow_length_ratio=0.1)
        # B labels further out than N labels, so the two sets do not cover each other
        ax.text(*(1.22 * A[i]), f"{label.lower()}{i + 1}", color=_COLORS[i], weight="bold",
                ha="left", va="bottom")
    if axis is not None:
        ax.plot(*np.outer([-1.2, 1.2], axis).T, "k--", lw=1)
    ax.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-1, 1), xlabel="n1", ylabel="n2", zlabel="n3")
    ax.set_box_aspect((1, 1, 1))
    tidy_3d(ax)


def _matrix_text(A):
    return "\n".join("[" + "  ".join(f"{x:+.3f}" for x in row) + "]" for row in A)


def tidy_3d(ax, nbins=4, labelpad=8):
    """Fewer, smaller tick labels on a 3-D axes, so that they do not run into each other
    or into the axis labels (the default puts 8 or 9 labels on each axis)."""
    from matplotlib.ticker import MaxNLocator

    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_major_locator(MaxNLocator(nbins=nbins, prune="lower"))
        axis.labelpad = labelpad
    ax.tick_params(labelsize=8, pad=1)


def slider(description, *, log=False, **kw):
    """A FloatSlider whose label names the quantity, its frame and its unit.

    End every label with the unit in parentheses, "(-)" for none. The label
    is shown in full (long labels are not cut off). The slider is 680 px wide,
    or the width of the notebook if that is less, so its value stays in view.

    The picture follows the slider while you drag it (``continuous_update``), not
    only when you let go. Keep each redraw fast (well under half a second): cache
    what does not change (tests/test_viz_live.py measures every explorer).
    """
    from ipywidgets import FloatLogSlider, FloatSlider, Layout

    if kw.pop("continuous_update", True) is not True:
        raise ValueError("explorer sliders redraw while they move: make the redraw fast instead")
    cls = FloatLogSlider if log else FloatSlider
    return cls(description=description, style={"description_width": "initial"},
               layout=Layout(width="100%", max_width="680px"), continuous_update=True, **kw)


def _render_png(fig, state, dpi=None):
    """The figure as PNG bytes, cut to a box that only grows: ``(png, (width, height))``.

    The notebook's inline backend cuts every picture to its own tight box, so the
    picture changes size while a slider moves (tick labels and titles change width)
    and the page jumps. Here the box is the union of the tight boxes so far for this
    picture (kept in ``state``), in whole pixels. The first box gets a margin at the
    sides, so that most explorers never need a larger one.

    It is also faster than savefig with "tight", which lays the figure out once
    without drawing to find the box and then draws it. Here only the first picture
    needs that layout pass: later ones are drawn into the known box at once, and the
    tight box is then read from the drawn figure (the same box, to the pixel). Only
    if it no longer fits is the picture drawn again, into the larger box.
    """
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from PIL import Image

    if dpi is not None:
        fig.dpi = dpi
    canvas = FigureCanvasAgg(fig)
    if "box" not in state:
        fig.draw_without_rendering()
        state["box"] = _grow_box(fig, canvas, None)
    while True:
        png = _save_png(fig, state["box"])
        box = _grow_box(fig, canvas, state["box"])
        if box == state["box"]:
            return png, Image.open(io.BytesIO(png)).size
        state["box"] = box


def _grow_box(fig, canvas, box):
    """The figure's tight box in whole pixels, joined with ``box``; with the first-box
    margin when there is no box yet."""
    dpi = fig.dpi
    tight = fig.get_tightbbox(canvas.get_renderer()).padded(plt.rcParams["savefig.pad_inches"])
    side, end = (_SIDE_MARGIN_IN, _END_MARGIN_IN) if box is None else (0.0, 0.0)
    new = (math.floor((tight.x0 - side) * dpi), math.floor((tight.y0 - end) * dpi),
           math.ceil((tight.x1 + side) * dpi), math.ceil((tight.y1 + end) * dpi))
    if box is None:
        return new
    return (min(new[0], box[0]), min(new[1], box[1]), max(new[2], box[2]), max(new[3], box[3]))


def _save_png(fig, box):
    from matplotlib.transforms import Bbox

    dpi = fig.dpi
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=dpi, pad_inches=0,
                bbox_inches=Bbox([[box[0] / dpi, box[1] / dpi], [box[2] / dpi, box[3] / dpi]]),
                facecolor=fig.get_facecolor(), edgecolor=fig.get_edgecolor(),
                pil_kwargs={"compress_level": 1})
    return out.getvalue()


# Margin of the first box of a live picture (inches). Tick labels and titles that
# change while a slider moves grow the tight box by up to about 0.25 in at a side
# and 0.02 in at the top or bottom (measured over all explorers, 2026-12-18).
_SIDE_MARGIN_IN = 0.3
_END_MARGIN_IN = 0.05


def _pad_lines(text, state):
    """Pad the text with empty lines to the most lines it had so far, so that what
    comes below it on the page does not move up and down while a slider moves."""
    n = text.count("\n")
    state["lines"] = max(state.get("lines", 0), n)
    return text + "\n" * (state["lines"] - n)


class _LivePanel:
    """The sliders, the picture and the printed text of one explorer.

    ipywidgets' interact clears its output and puts in a new picture for every slider
    step. A new picture has no height until the browser has decoded it, so for a frame
    the picture is gone and the page below jumps up (Burki, 2026-12-18). Here the
    picture is an Image widget whose data is replaced in place: the browser shows the
    old picture until the new one is ready. The text is replaced in one step, padded to
    a fixed number of lines, and the picture keeps its size (see _render_png).
    """

    def __init__(self, show, controls):
        from ipywidgets import Layout, Output, VBox

        self.show, self.controls = show, controls
        self.images, self.state, self.text_state = [], {}, {}
        self.pictures = VBox(layout=Layout(align_items="flex-start"))
        self.text = Output()
        self.box = VBox([*controls.values(), self.pictures, self.text])
        self.box.add_class("widget-interact")
        self.box.add_class("gnclab-live")
        for w in controls.values():
            w.observe(self.redraw, names="value")
        self.redraw()

    def redraw(self, _change=None):
        from ipywidgets import Image

        pngs = []

        def grab(*_a, **_k):
            for num in plt.get_fignums():
                pngs.append(_render_png(plt.figure(num), self.state.setdefault(len(pngs), {}))[0])
            plt.close("all")

        printed, error = io.StringIO(), ""
        old_show = plt.show
        plt.show = grab
        try:
            with contextlib.redirect_stdout(printed):
                self.show(**{name: w.value for name, w in self.controls.items()})
            grab()
        except Exception:  # noqa: BLE001 - shown under the picture, as interact does
            plt.close("all")
            error = traceback.format_exc()
        finally:
            plt.show = old_show
        while len(self.images) < len(pngs):
            self.images.append(Image(format="png"))
            self.pictures.children = tuple(self.images)
        for i, img in enumerate(self.images):
            if i < len(pngs):
                if img.value != pngs[i]:
                    img.value = pngs[i]
                img.layout.display = None
            else:
                img.layout.display = "none"
        text = printed.getvalue()
        outputs = []
        if text or self.text_state.get("lines"):
            outputs.append({"output_type": "stream", "name": "stdout",
                            "text": _pad_lines(text, self.text_state)})
        if error:
            outputs.append({"output_type": "stream", "name": "stderr", "text": error})
        if tuple(outputs) != tuple(self.text.outputs):
            self.text.outputs = tuple(outputs)


def _live(show, **controls):
    """Like ipywidgets' interact with the same arguments, without flicker while a slider moves.

    Where something else has put in its own ``ipywidgets.interact`` (the phone app, the
    textbook build, the tests), that one is used, so they see the explorer as before.
    The explorers import it as ``interact`` (the tests find them by that call).
    """
    import ipywidgets

    other = ipywidgets.interact
    if type(other).__name__ != "_InteractFactory":
        return other(show, **controls)
    from IPython.display import display

    display(_LivePanel(show, controls).box)
    return show


def axis_angle_explorer():
    """Sliders: axis (azimuth, elevation) and angle. Shows frames, A, trace."""
    interact = _live

    def show(azimuth=30.0, elevation=40.0, angle=60.0):
        az, el = np.radians([azimuth, elevation])
        e = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        A = _A_rotvec(e * np.radians(angle))
        fig = plt.figure(figsize=(5, 5))
        ax = fig.add_subplot(projection="3d")
        draw_frames(ax, A, axis=e)
        plt.show()
        print(f"axis e (in N) = {np.round(e, 3)}\nangle = {angle:.1f} deg\n\nA_BN =\n"
              f"{_matrix_text(A)}\n\ntrace(A) = {np.trace(A):+.4f}\n"
              f"A @ e = {np.round(A @ e, 3)}   (compare with e)\n"
              f"det(A) = {np.linalg.det(A):+.4f}")

    interact(show,
             azimuth=slider("axis e: azimuth in N, from n1 toward n2 (deg)",
                            min=-180, max=180, step=5, value=30),
             elevation=slider("axis e: elevation above the n1-n2 plane (deg)",
                              min=-90, max=90, step=5, value=40),
             angle=slider("rotation angle about e (deg)", min=0, max=360, step=5, value=60))


def euler_explorer():
    """Sliders for 3-2-1 Euler angles. Watch what happens near pitch = 90 deg."""
    interact = _live

    def show(yaw=30.0, pitch=20.0, roll=10.0):
        A = Rot.from_euler("ZYX", [yaw, pitch, roll], degrees=True).as_matrix().T
        fig = plt.figure(figsize=(5, 5))
        ax = fig.add_subplot(projection="3d")
        draw_frames(ax, A)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            back = Rot.from_matrix(A.T).as_euler("ZYX", degrees=True)
        locked = any("Gimbal lock" in str(w.message) for w in caught)
        note = ("\nGimbal lock: yaw and roll turn about the same axis here, so only their "
                "sum (or difference) is defined.\nThe read-back sets roll to 0 and puts "
                "all of it into yaw.\n" if locked else "")
        plt.show()
        print(f"A_BN =\n{_matrix_text(A)}\n\nangles read back from A (deg):\n"
              f"yaw {back[0]:+.2f}  pitch {back[1]:+.2f}  roll {back[2]:+.2f}\n{note}\n"
              "Set pitch to 90 deg, then move yaw and roll.\n"
              "Watch the frame and the angles read back.")

    interact(show,
             yaw=slider("1st, yaw about axis 3 (deg)", min=-180, max=180, step=1, value=30),
             pitch=slider("2nd, pitch about the new axis 2 (deg)", min=-90, max=90, step=0.5, value=20),
             roll=slider("3rd, roll about the new axis 1 (deg)", min=-180, max=180, step=1, value=10))


def gimbal_lock_rates():
    """Euler-angle rates needed for a constant, modest body rate as pitch -> 90 deg."""
    from scipy.linalg import expm
    omega = np.array([0.0, 0.05, 0.05])  # rad/s
    wx = np.array([[0, -omega[2], omega[1]], [omega[2], 0, -omega[0]], [-omega[1], omega[0], 0]])
    pitches = np.linspace(0, 89.9, 400)
    rates = []
    h = 1e-5
    for p in pitches:
        A = Rot.from_euler("ZYX", [0, p, 30], degrees=True).as_matrix().T
        e1 = Rot.from_matrix((expm(-wx * h) @ A).T).as_euler("ZYX")
        e0 = Rot.from_matrix((expm(wx * h) @ A).T).as_euler("ZYX")
        rates.append(np.abs((e1 - e0 + np.pi) % (2 * np.pi) - np.pi).max() / (2 * h))
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.semilogy(pitches, np.degrees(rates))
    ax.axhline(np.degrees(np.linalg.norm(omega)), color="0.5", ls="--", label="|omega| (body)")
    ax.set(xlabel="pitch theta (deg)", ylabel="largest Euler rate (deg/s)",
           title="Same body rate, but the Euler rates explode near 90 deg")
    ax.legend()
    plt.show()


def double_cover():
    """Quaternion components for a rotation from 0 to 720 deg about one axis."""
    e = np.array([1.0, 2.0, 2.0]) / 3.0
    angles = np.linspace(0, 720, 721)
    q = np.array([np.r_[e * np.sin(np.radians(a) / 2), np.cos(np.radians(a) / 2)] for a in angles])
    fig, ax = plt.subplots(figsize=(7, 3.5))
    for i, name in enumerate(["q1", "q2", "q3", "q4"]):
        ax.plot(angles, q[:, i], label=name)
    for x in (360, 720):
        ax.axvline(x, color="0.5", ls=":")
    ax.set(xlabel="rotation angle (deg)", ylabel="component",
           title="After 360 deg the frame is back, but q = -q_start")
    ax.legend(ncol=4)
    plt.show()
