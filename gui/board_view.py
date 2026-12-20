# gui/board_view.py - draws an N x N board. It only draws: it knows nothing about searching.
import customtkinter as ctk

from gui import theme


class BoardView(ctk.CTkFrame):
    def __init__(self, master, n):
        super().__init__(master, fg_color="transparent")
        self.n = n
        self.tiles = []
        self.shown = []  # what each tile currently shows, as (text, color), to redraw only changes
        self.set_size(n)

    def set_size(self, n):
        """Destroy the old tiles and create n*n new ones that fit the same area."""
        for tile in self.tiles:
            tile.destroy()
        self.n = n
        cell = min(theme.MAX_TILE_PIXELS, theme.BOARD_PIXELS // n)
        side = cell - 2 * theme.TILE_GAP
        font = ("Arial", int(cell * theme.TILE_FONT_RATIO), "bold")
        self.tiles = []
        for index in range(n * n):
            label = ctk.CTkLabel(self, text="", width=side, height=side,
                                 corner_radius=theme.TILE_CORNER_RADIUS, font=font)
            label.grid(row=index // n, column=index % n, padx=theme.TILE_GAP, pady=theme.TILE_GAP)
            self.tiles.append(label)
        self.shown = [None] * (n * n)

    def show(self, state, color=None):
        """Draw a state. `color` (optional) paints every tile that color.

        By default a tile gets the color of its goal row, so the rows "form"
        while the solution plays.
        """
        for index, number in enumerate(state):
            if number == 0:
                look = ("", theme.BLANK_COLOR)
            else:
                goal_row = (number - 1) // self.n
                look = (str(number), color or theme.ROW_COLORS[goal_row % len(theme.ROW_COLORS)])
            if look != self.shown[index]:
                self.tiles[index].configure(text=look[0], fg_color=look[1])
                self.shown[index] = look
