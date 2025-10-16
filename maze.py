"""
Maze Escape GUI (Tkinter)

Features:
- Enter maze size and generate an editable grid where each cell can be toggled
  between open (0) and wall (1).
- Set Start and Goal by toggling modes and clicking cells (defaults: Start=(0,0), Goal=(n-1,n-1)).
- Move using directional buttons (N, S, E, W) or by entering a sequence (e.g. ESSE) and pressing Play.
- Visual feedback: current position highlighted, walls shown, goal shown.
- "Solve" button uses BFS to find shortest path and shows the move sequence.
- "Reset" to restart position.

Run: python maze_gui.py
Requires: Python 3.x (no external libraries)
"""

import tkinter as tk
from tkinter import messagebox
from collections import deque

CELL_SIZE = 40
PADDING = 10

class MazeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Escape - GUI")
        self.size = 3
        self.grid = []  # 2D list of 0/1
        self.start = (0, 0)
        self.goal = (2, 2)
        self.player = self.start
        self.mode = tk.StringVar(value='toggle')  # toggle, set_start, set_goal

        # Top controls
        control_frame = tk.Frame(root)
        control_frame.pack(padx=8, pady=8, anchor='nw')

        tk.Label(control_frame, text="Maze size:").grid(row=0, column=0, sticky='w')
        self.size_var = tk.IntVar(value=3)
        self.size_entry = tk.Entry(control_frame, textvariable=self.size_var, width=4)
        self.size_entry.grid(row=0, column=1, padx=(4,10))

        tk.Button(control_frame, text="Generate Grid", command=self.generate_grid).grid(row=0, column=2)
        tk.Button(control_frame, text="Clear Walls", command=self.clear_walls).grid(row=0, column=3, padx=6)
        tk.Button(control_frame, text="Reset Player", command=self.reset_player).grid(row=0, column=4, padx=6)

        # Mode radio
        mode_frame = tk.Frame(control_frame)
        mode_frame.grid(row=1, column=0, columnspan=5, pady=(8,0), sticky='w')
        tk.Radiobutton(mode_frame, text="Toggle Wall/Open", variable=self.mode, value='toggle').pack(side='left')
        tk.Radiobutton(mode_frame, text="Set Start", variable=self.mode, value='set_start').pack(side='left', padx=6)
        tk.Radiobutton(mode_frame, text="Set Goal", variable=self.mode, value='set_goal').pack(side='left', padx=6)

        # Canvas for grid
        self.canvas_frame = tk.Frame(root)
        self.canvas_frame.pack(padx=8, pady=8)

        self.canvas = tk.Canvas(self.canvas_frame, bg='white')
        self.canvas.pack()
        self.canvas.bind('<Button-1>', self.on_canvas_click)

        # Right controls: movement and input
        right_frame = tk.Frame(root)
        right_frame.pack(padx=8, pady=8, anchor='nw')

        moves_frame = tk.LabelFrame(right_frame, text='Move Controls')
        moves_frame.pack(fill='x', pady=(0,8))

        tk.Button(moves_frame, text='N', width=4, command=lambda: self.move('N')).grid(row=0, column=1)
        tk.Button(moves_frame, text='W', width=4, command=lambda: self.move('W')).grid(row=1, column=0)
        tk.Button(moves_frame, text='S', width=4, command=lambda: self.move('S')).grid(row=1, column=1)
        tk.Button(moves_frame, text='E', width=4, command=lambda: self.move('E')).grid(row=1, column=2)

        # Sequence input
        seq_frame = tk.LabelFrame(right_frame, text='Sequence / Auto')
        seq_frame.pack(fill='x', pady=(0,8))
        tk.Label(seq_frame, text='Sequence:').grid(row=0, column=0)
        self.seq_entry = tk.Entry(seq_frame, width=20)
        self.seq_entry.grid(row=0, column=1, padx=6)
        tk.Button(seq_frame, text='Play', command=self.play_sequence).grid(row=0, column=2)
        tk.Button(seq_frame, text='Solve (BFS)', command=self.solve_bfs).grid(row=0, column=3, padx=6)

        # Status
        status_frame = tk.Frame(right_frame)
        status_frame.pack(fill='x')
        self.status_var = tk.StringVar(value='Ready')
        tk.Label(status_frame, textvariable=self.status_var).pack()

        # Initialize
        self.generate_grid()

    # -------------------- Grid generation & drawing --------------------
    def generate_grid(self):
        try:
            n = int(self.size_var.get())
        except Exception:
            messagebox.showerror('Error', 'Size must be a positive integer')
            return
        if n <= 0:
            messagebox.showerror('Error', 'Size must be positive')
            return
        self.size = n
        # default grid: all zeros
        self.grid = [[0 for _ in range(n)] for _ in range(n)]
        self.start = (0, 0)
        self.goal = (n-1, n-1)
        self.player = self.start
        self.draw_grid()
        self.status_var.set('Grid generated. Click cells to toggle walls or set start/goal.')

    def clear_walls(self):
        for r in range(self.size):
            for c in range(self.size):
                self.grid[r][c] = 0
        self.draw_grid()
        self.status_var.set('All walls cleared.')

    def reset_player(self):
        self.player = self.start
        self.draw_grid()
        self.status_var.set('Player reset to start.')

    def draw_grid(self):
        n = self.size
        width = n * CELL_SIZE + 2 * PADDING
        height = n * CELL_SIZE + 2 * PADDING
        self.canvas.config(width=width, height=height)
        self.canvas.delete('all')
        self.rects = {}
        for r in range(n):
            for c in range(n):
                x1 = PADDING + c * CELL_SIZE
                y1 = PADDING + r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                fill = 'white'
                if self.grid[r][c] == 1:
                    fill = 'black'
                elif (r, c) == self.goal:
                    fill = 'lightgreen'
                elif (r, c) == self.start:
                    fill = 'lightblue'

                # player highlight overrides start/goal
                if (r, c) == self.player:
                    fill = 'orange'

                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline='gray')
                text = self.canvas.create_text(x1 + CELL_SIZE/2, y1 + CELL_SIZE/2, text='' if self.grid[r][c]==0 else 'X', fill='white')
                self.rects[(r, c)] = (rect, text)

    def on_canvas_click(self, event):
        # determine cell
        x = event.x - PADDING
        y = event.y - PADDING
        if x < 0 or y < 0:
            return
        c = x // CELL_SIZE
        r = y // CELL_SIZE
        if r < 0 or r >= self.size or c < 0 or c >= self.size:
            return

        mode = self.mode.get()
        if mode == 'toggle':
            # toggle wall/open
            self.grid[r][c] = 0 if self.grid[r][c] == 1 else 1
            # if toggling makes start or goal a wall, revert
            if (r,c) == self.start and self.grid[r][c] == 1:
                messagebox.showwarning('Warning', 'Start cell cannot be a wall. Reverting.')
                self.grid[r][c] = 0
            if (r,c) == self.goal and self.grid[r][c] == 1:
                messagebox.showwarning('Warning', 'Goal cell cannot be a wall. Reverting.')
                self.grid[r][c] = 0
        elif mode == 'set_start':
            if self.grid[r][c] == 1:
                messagebox.showwarning('Warning', 'Cannot set start on a wall.')
            else:
                self.start = (r, c)
                self.player = self.start
        elif mode == 'set_goal':
            if self.grid[r][c] == 1:
                messagebox.showwarning('Warning', 'Cannot set goal on a wall.')
            else:
                self.goal = (r, c)
        self.draw_grid()

    # -------------------- Movement & simulation --------------------
    def move(self, direction):
        r, c = self.player
        dr, dc = 0, 0
        if direction == 'N':
            dr = -1
        elif direction == 'S':
            dr = 1
        elif direction == 'E':
            dc = 1
        elif direction == 'W':
            dc = -1
        nr, nc = r + dr, c + dc
        # boundary
        if not (0 <= nr < self.size and 0 <= nc < self.size):
            self.status_var.set(f'Out of bounds move to ({nr},{nc}).')
            return False
        # wall
        if self.grid[nr][nc] == 1:
            self.status_var.set(f'Hit wall at ({nr},{nc}).')
            return False
        # perform move
        self.player = (nr, nc)
        self.draw_grid()
        if self.player == self.goal:
            self.status_var.set('Goal reached!')
            messagebox.showinfo('Success', 'You have reached the goal!')
        else:
            self.status_var.set(f'Moved to {self.player}.')
        return True

    def play_sequence(self):
        seq = self.seq_entry.get().strip().upper()
        if not seq:
            messagebox.showwarning('Warning', 'Enter a sequence like ESSE or NSEW.')
            return
        # validate
        for ch in seq:
            if ch not in 'NSEW':
                messagebox.showerror('Error', f'Invalid character in sequence: {ch}')
                return
        # animate
        self._animate_seq(seq, 0)

    def _animate_seq(self, seq, idx):
        if idx >= len(seq):
            return
        ch = seq[idx]
        ok = self.move(ch)
        if not ok:
            return
        # schedule next
        self.root.after(400, lambda: self._animate_seq(seq, idx+1))

    # -------------------- BFS Solver --------------------
    def solve_bfs(self):
        n = self.size
        start = self.start
        goal = self.goal
        q = deque([start])
        parent = {start: None}
        move_from = {}
        dirs = {'N':(-1,0),'S':(1,0),'E':(0,1),'W':(0,-1)}
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            for m, (dr, dc) in dirs.items():
                nr, nc = cur[0]+dr, cur[1]+dc
                if 0 <= nr < n and 0 <= nc < n and self.grid[nr][nc] == 0:
                    nxt = (nr, nc)
                    if nxt not in parent:
                        parent[nxt] = cur
                        move_from[nxt] = m
                        q.append(nxt)
        if goal not in parent:
            messagebox.showinfo('No path', 'No path exists from start to goal.')
            self.status_var.set('No path found.')
            return
        # reconstruct
        path_moves = []
        node = goal
        while parent[node] is not None:
            path_moves.append(move_from[node])
            node = parent[node]
        path_moves.reverse()
        seq = ''.join(path_moves)
        self.seq_entry.delete(0, 'end')
        self.seq_entry.insert(0, seq)
        messagebox.showinfo('Path found', f'Shortest sequence: {seq}')
        self.status_var.set(f'Path found: {seq}')


if __name__ == '__main__':
    root = tk.Tk()
    app = MazeGUI(root)
    root.mainloop()
