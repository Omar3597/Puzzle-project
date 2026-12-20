# gui/charts_view.py - the comparison charts. It only draws what it is given.
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from gui import theme


class ChartsView(ctk.CTkFrame):
    def __init__(self, master, algorithms):
        """`algorithms` is the ALGORITHMS registry: it gives the order, short names and categories."""
        super().__init__(master)
        self.algorithms = algorithms

        ctk.CTkLabel(self, text="Performance Comparison",
                     font=("Arial", 18, "bold")).pack(pady=(10, 0))
        self.figure = Figure(figsize=theme.CHART_FIGURE_SIZE, facecolor=theme.CHART_BACKGROUND)
        self.ax_time = self.figure.add_subplot(211)
        self.ax_nodes = self.figure.add_subplot(212)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        self.show({})

    def show(self, results):
        """Redraw both charts. `results` maps an algorithm name to its SearchResult."""
        infos = [info for info in self.algorithms if info.name in results]
        outcomes = [results[info.name] for info in infos]
        labels = [info.short for info in infos]
        colors = [theme.CATEGORY_COLORS[info.category] for info in infos]

        for ax in (self.ax_time, self.ax_nodes):
            ax.clear()
            ax.set_facecolor(theme.CHART_BACKGROUND)
            ax.tick_params(colors=theme.CHART_TEXT, labelsize=8)
            for spine in ax.spines.values():
                spine.set_color(theme.CHART_BORDER)

        if infos:
            self.draw_time(labels, colors, outcomes)
            self.draw_nodes_and_length(labels, colors, outcomes)
            self.draw_legends(infos, outcomes)
        else:
            self.draw_empty()
        self.figure.tight_layout()
        self.canvas.draw()

    def draw_empty(self):
        """Before any run, empty axes with numbers would mean nothing: say what to do instead."""
        for ax, title in ((self.ax_time, "Execution Time (s)"),
                          (self.ax_nodes, "Nodes vs Path Length")):
            ax.set_title(title, color=theme.CHART_TEXT, fontsize=11)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.text(0.5, 0.5, "Run an algorithm to fill this chart", color=theme.CHART_TEXT,
                    ha="center", va="center", transform=ax.transAxes, fontsize=9)

    def draw_time(self, labels, colors, outcomes):
        self.ax_time.set_title("Execution Time (s)", color=theme.CHART_TEXT, fontsize=11)
        bars = self.ax_time.bar(labels, [outcome.time for outcome in outcomes], color=colors)
        self.mark_unsolved(bars, outcomes)

    def draw_nodes_and_length(self, labels, colors, outcomes):
        self.ax_nodes.set_title("Nodes (solid) vs Path Length (faded)",
                                color=theme.CHART_TEXT, fontsize=11)
        positions = list(range(len(outcomes)))
        nodes = self.ax_nodes.bar([p - 0.2 for p in positions],
                                  [outcome.expanded_nodes for outcome in outcomes],
                                  width=0.4, color=colors)
        lengths = self.ax_nodes.bar([p + 0.2 for p in positions],
                                    [len(outcome.path) - 1 for outcome in outcomes],
                                    width=0.4, color=colors, alpha=theme.PATH_BAR_ALPHA)
        self.mark_unsolved(nodes, outcomes)
        self.mark_unsolved(lengths, outcomes)
        self.ax_nodes.set_xticks(positions)
        self.ax_nodes.set_xticklabels(labels)
        self.ax_nodes.set_yscale("symlog")  # nodes are much bigger than path length

    def mark_unsolved(self, bars, outcomes):
        """A failed run (limit, stuck, cancelled) gets a grey hatched bar."""
        for bar, outcome in zip(bars, outcomes):
            if not outcome.solved:
                bar.set_facecolor(theme.UNSOLVED_COLOR)
                bar.set_edgecolor(theme.CHART_TEXT)
                bar.set_hatch(theme.UNSOLVED_HATCH)

    def draw_legends(self, infos, outcomes):
        """One legend entry per category shown, plus one for 'not solved' when needed."""
        categories = [category for category in theme.CATEGORY_COLORS
                      if any(info.category == category for info in infos)]
        handles = [Patch(facecolor=theme.CATEGORY_COLORS[category], label=category)
                   for category in categories]
        if any(not outcome.solved for outcome in outcomes):
            handles.append(Patch(facecolor=theme.UNSOLVED_COLOR, edgecolor=theme.CHART_TEXT,
                                 hatch=theme.UNSOLVED_HATCH, label="Not solved"))
        if handles:
            self.ax_time.legend(handles=handles, facecolor=theme.CHART_BACKGROUND,
                                labelcolor=theme.CHART_TEXT, fontsize=7, loc="upper right")
