# gui/sidebar.py - the controls. It only reports clicks through callbacks: it has no logic of its own.
import customtkinter as ctk

from gui import theme


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, algorithm_names, on_shuffle, on_run, on_run_all, on_cancel):
        """Callbacks: on_shuffle(size, moves), on_run(algorithm_name), on_run_all(), on_cancel()."""
        super().__init__(master, width=theme.SIDEBAR_WIDTH)
        self.on_shuffle = on_shuffle
        self.on_run = on_run
        self.on_run_all = on_run_all
        self.on_cancel = on_cancel

        ctk.CTkLabel(self, text="N-Puzzle AI Solver",
                     font=("Arial", 22, "bold")).pack(padx=20, pady=(20, 10))

        ctk.CTkLabel(self, text="Board size N").pack()
        self.size_menu = ctk.CTkOptionMenu(self, values=[str(n) for n in theme.BOARD_SIZES],
                                           width=220, command=self.size_chosen)
        self.size_menu.set(str(theme.DEFAULT_SIZE))
        self.size_menu.pack(pady=5)

        self.moves_label = ctk.CTkLabel(self, text="")
        self.moves_label.pack(pady=(10, 0))
        self.moves_slider = ctk.CTkSlider(
            self, from_=theme.MIN_SHUFFLE_MOVES, to=theme.MAX_SHUFFLE_MOVES, width=220,
            number_of_steps=theme.MAX_SHUFFLE_MOVES - theme.MIN_SHUFFLE_MOVES,
            command=self.moves_changed)
        self.moves_slider.set(theme.DEFAULT_SHUFFLE_MOVES)
        self.moves_slider.pack(pady=5)
        self.moves_changed(theme.DEFAULT_SHUFFLE_MOVES)

        self.shuffle_button = ctk.CTkButton(self, text="Shuffle", command=self.shuffle_clicked)
        self.shuffle_button.pack(pady=(10, 5))

        ctk.CTkLabel(self, text="Algorithm").pack(pady=(20, 0))
        self.algorithm_menu = ctk.CTkOptionMenu(self, values=algorithm_names, width=220)
        self.algorithm_menu.pack(pady=5)

        self.run_button = ctk.CTkButton(
            self, text="RUN SELECTED ALGORITHM", fg_color=theme.RUN_COLOR,
            hover_color=theme.RUN_HOVER_COLOR,
            command=lambda: self.on_run(self.algorithm_menu.get()))
        self.run_button.pack(pady=(15, 5))
        self.run_all_button = ctk.CTkButton(self, text="Run all algorithms",
                                            command=self.on_run_all)
        self.run_all_button.pack(pady=5)
        self.cancel_button = ctk.CTkButton(
            self, text="Cancel", fg_color=theme.CANCEL_COLOR, hover_color=theme.CANCEL_HOVER_COLOR,
            command=self.on_cancel, state="disabled")
        self.cancel_button.pack(pady=5)

        self.status = ctk.CTkLabel(self, text="Ready", wraplength=theme.SIDEBAR_WIDTH - 40,
                                   justify="left")
        self.status.pack(padx=15, pady=10)

        self.locked_while_running = [self.size_menu, self.moves_slider, self.shuffle_button,
                                     self.algorithm_menu, self.run_button, self.run_all_button]

    # ---------- reading and writing the controls ----------
    def set_status(self, text):
        self.status.configure(text=text)

    def set_running(self, running):
        """While something runs, only Cancel works."""
        for widget in self.locked_while_running:
            widget.configure(state="disabled" if running else "normal")
        self.cancel_button.configure(state="normal" if running else "disabled")

    # ---------- reporting clicks ----------
    def selected_moves(self):
        return int(round(self.moves_slider.get()))

    def moves_changed(self, value):
        self.moves_label.configure(text=f"Shuffle moves: {int(round(value))}")

    def size_chosen(self, size_text):
        self.on_shuffle(int(size_text), self.selected_moves())

    def shuffle_clicked(self):
        self.on_shuffle(int(self.size_menu.get()), self.selected_moves())
