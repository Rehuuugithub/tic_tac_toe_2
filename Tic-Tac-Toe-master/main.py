from tkinter import *
from tkinter import font
import numpy as np
import random
import threading
import time
import pygame
import os

# Initialize pygame mixer for sound
pygame.mixer.init()

# Game Settings
size_of_board = 600
symbol_size = (size_of_board / 3 - size_of_board / 8) / 2
symbol_thickness = 50

# Modern Color Palette
bg_color = '#1a1a2e'
grid_color = '#16213e'
accent_color = '#0f3460'
symbol_X_color = '#e94560'
symbol_O_color = '#00d9ff'
win_line_color = '#ffd700'
text_primary = '#ffffff'
text_secondary = '#a8a8a8'
button_color = '#533483'
button_hover = '#7a5cb8'
green_accent = '#00ff88'

class SoundManager:
    """Manages game sounds using custom WAV files"""
    def __init__(self):
        self.enabled = True
        self.sounds_loaded = False
        self.load_sounds()
    
    def load_sounds(self):
        """Load sound files from the same directory as the script"""
        try:
            # Get the directory where the script is located
            script_dir = os.path.dirname(os.path.abspath(__file__))
            
            # Load sound files
            self.click_sound = pygame.mixer.Sound(os.path.join(script_dir, 'click.wav'))
            self.win_sound = pygame.mixer.Sound(os.path.join(script_dir, 'win.wav'))
            self.tie_sound = pygame.mixer.Sound(os.path.join(script_dir, 'tie.wav'))
            
            # Set volume (0.0 to 1.0)
            self.click_sound.set_volume(0.5)
            self.win_sound.set_volume(0.7)
            self.tie_sound.set_volume(0.6)
            
            self.sounds_loaded = True
            print("Sounds loaded successfully!")
        except Exception as e:
            print(f"Could not load sound files: {e}")
            print("Please ensure click.wav, win.wav, and tie.wav are in the same folder as this script")
            self.sounds_loaded = False
    
    def play_click(self):
        if self.enabled and self.sounds_loaded:
            try:
                self.click_sound.play()
            except:
                pass
    
    def play_win(self):
        if self.enabled and self.sounds_loaded:
            try:
                self.win_sound.play()
            except:
                pass
    
    def play_tie(self):
        if self.enabled and self.sounds_loaded:
            try:
                self.tie_sound.play()
            except:
                pass

class MenuScreen:
    """Main menu screen for game mode selection"""
    def __init__(self, master, on_mode_selected):
        self.master = master
        self.on_mode_selected = on_mode_selected
        self.setup_ui()
        
    def setup_ui(self):
        # Main container
        self.container = Frame(self.master, bg=bg_color)
        self.container.pack(fill=BOTH, expand=True)
        
        # Title with gradient effect
        title_frame = Frame(self.container, bg=bg_color)
        title_frame.pack(pady=50)
        
        title_label = Label(
            title_frame,
            text="TIC TAC TOE",
            font=("Arial Black", 48, "bold"),
            fg=symbol_X_color,
            bg=bg_color
        )
        title_label.pack()
        
        subtitle = Label(
            title_frame,
            text="ULTIMATE EDITION",
            font=("Arial", 16),
            fg=symbol_O_color,
            bg=bg_color
        )
        subtitle.pack()
        
        # Game mode selection frame
        mode_frame = Frame(self.container, bg=bg_color)
        mode_frame.pack(expand=True)
        
        mode_label = Label(
            mode_frame,
            text="Choose Game Mode",
            font=("Arial", 24),
            fg=text_primary,
            bg=bg_color
        )
        mode_label.pack(pady=20)
        
        # Buttons container
        buttons_frame = Frame(mode_frame, bg=bg_color)
        buttons_frame.pack(pady=20)
        
        # Player vs Player button
        self.pvp_btn = self.create_styled_button(
            buttons_frame,
            "👥 Player vs Player",
            lambda: self.select_mode("pvp")
        )
        self.pvp_btn.pack(pady=10)
        
        # Player vs AI button
        self.pva_btn = self.create_styled_button(
            buttons_frame,
            "🤖 Player vs AI",
            lambda: self.select_mode("ai")
        )
        self.pva_btn.pack(pady=10)
        
        # Footer with instructions
        footer_frame = Frame(self.container, bg=bg_color)
        footer_frame.pack(side=BOTTOM, pady=20)
        
        footer = Label(
            footer_frame,
            text="Click to select game mode",
            font=("Arial", 12),
            fg=text_secondary,
            bg=bg_color
        )
        footer.pack()
        
        # Fullscreen toggle instruction
        fullscreen_info = Label(
            footer_frame,
            text="Press F11 to toggle fullscreen | ESC to exit fullscreen",
            font=("Arial", 10),
            fg=text_secondary,
            bg=bg_color
        )
        fullscreen_info.pack(pady=5)
    
    def create_styled_button(self, parent, text, command):
        btn = Button(
            parent,
            text=text,
            font=("Arial", 18, "bold"),
            fg=text_primary,
            bg=button_color,
            activebackground=button_hover,
            activeforeground=text_primary,
            bd=0,
            padx=40,
            pady=15,
            cursor="hand2",
            command=command
        )
        
        # Hover effects
        btn.bind("<Enter>", lambda e: btn.config(bg=button_hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=button_color))
        
        return btn
    
    def select_mode(self, mode):
        self.container.destroy()
        self.on_mode_selected(mode)

class Tic_Tac_Toe:
    def __init__(self):
        self.window = Tk()
        self.window.title('Tic-Tac-Toe Ultimate')
        self.window.configure(bg=bg_color)
        
        # Window settings
        self.window.geometry("700x750")
        self.window.minsize(700, 750)
        
        # Fullscreen state
        self.fullscreen = False
        
        # Bind fullscreen keys
        self.window.bind('<F11>', self.toggle_fullscreen)
        self.window.bind('<Escape>', self.exit_fullscreen)
        
        # Sound manager
        self.sound = SoundManager()
        
        # Game state
        self.game_mode = None
        self.ai_difficulty = "medium"
        
        # Show menu first
        self.show_menu()
        
    def toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode"""
        self.fullscreen = not self.fullscreen
        self.window.attributes('-fullscreen', self.fullscreen)
        return "break"
    
    def exit_fullscreen(self, event=None):
        """Exit fullscreen mode"""
        self.fullscreen = False
        self.window.attributes('-fullscreen', False)
        return "break"
        
    def show_menu(self):
        self.menu = MenuScreen(self.window, self.start_game)
        
    def start_game(self, mode):
        self.game_mode = mode
        self.setup_game_board()
        self.initialize_game_state()
        
    def setup_game_board(self):
        # Main game container
        self.game_container = Frame(self.window, bg=bg_color)
        self.game_container.pack(fill=BOTH, expand=True)
        
        # Top controls frame
        controls_frame = Frame(self.game_container, bg=bg_color)
        controls_frame.pack(fill=X, padx=20, pady=5)
        
        # Fullscreen button
        fullscreen_btn = Button(
            controls_frame,
            text="⛶ Fullscreen (F11)",
            font=("Arial", 10),
            fg=text_secondary,
            bg=accent_color,
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self.toggle_fullscreen
        )
        fullscreen_btn.pack(side=RIGHT)
        
        # Back to menu button
        back_btn = Button(
            controls_frame,
            text="← Back to Menu",
            font=("Arial", 10),
            fg=text_secondary,
            bg=accent_color,
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self.back_to_menu
        )
        back_btn.pack(side=LEFT)
        
        # Header with scores
        self.header = Frame(self.game_container, bg=bg_color)
        self.header.pack(fill=X, pady=10)
        
        # Current player indicator
        self.current_player_label = Label(
            self.header,
            text="",
            font=("Arial", 20, "bold"),
            fg=text_primary,
            bg=bg_color
        )
        self.current_player_label.pack()
        
        # Score display
        self.score_frame = Frame(self.header, bg=bg_color)
        self.score_frame.pack(pady=5)
        
        self.score_label = Label(
            self.score_frame,
            text="",
            font=("Arial", 14),
            fg=text_secondary,
            bg=bg_color
        )
        self.score_label.pack()
        
        # Canvas with modern styling
        canvas_frame = Frame(self.game_container, bg=accent_color, padx=20, pady=20)
        canvas_frame.pack()
        
        self.canvas = Canvas(
            canvas_frame,
            width=size_of_board,
            height=size_of_board,
            bg=grid_color,
            highlightthickness=0
        )
        self.canvas.pack()
        
        # Sound toggle
        sound_frame = Frame(self.game_container, bg=bg_color)
        sound_frame.pack(pady=10)
        
        self.sound_btn = Button(
            sound_frame,
            text="🔊 Sound: ON",
            font=("Arial", 12),
            fg=text_secondary,
            bg=accent_color,
            bd=0,
            padx=15,
            pady=5,
            cursor="hand2",
            command=self.toggle_sound
        )
        self.sound_btn.pack()
        
        # Bind click event
        self.window.bind('<Button-1>', self.click)
        
        # Initialize board graphics
        self.initialize_board()
    
    def back_to_menu(self):
        """Return to the main menu"""
        self.game_container.destroy()
        self.show_menu()
    
    def toggle_sound(self):
        """Toggle sound on/off"""
        self.sound.enabled = not self.sound.enabled
        if self.sound.enabled:
            self.sound_btn.config(text="🔊 Sound: ON")
        else:
            self.sound_btn.config(text="🔇 Sound: OFF")
        
    def initialize_game_state(self):
        self.player_X_turns = True
        self.board_status = np.zeros(shape=(3, 3))
        self.player_X_starts = True
        self.reset_board = False
        self.gameover = False
        self.tie = False
        self.X_wins = False
        self.O_wins = False
        self.X_score = 0
        self.O_score = 0
        self.tie_score = 0
        self.winning_line = None
        self.update_display()
        
    def initialize_board(self):
        # Draw grid with modern style
        for i in range(2):
            # Vertical lines
            self.canvas.create_line(
                (i + 1) * size_of_board / 3, 20,
                (i + 1) * size_of_board / 3, size_of_board - 20,
                fill=accent_color, width=4
            )
        
        for i in range(2):
            # Horizontal lines
            self.canvas.create_line(
                20, (i + 1) * size_of_board / 3,
                size_of_board - 20, (i + 1) * size_of_board / 3,
                fill=accent_color, width=4
            )
    
    def update_display(self):
        player = "X" if self.player_X_turns else "O"
        opponent = "AI" if self.game_mode == "ai" else "Player 2"
        
        if self.game_mode == "ai":
            current = "Your turn (X)" if self.player_X_turns else "AI's turn (O)"
        else:
            current = f"Player 1's turn (X)" if self.player_X_turns else f"Player 2's turn (O)"
        
        self.current_player_label.config(
            text=current,
            fg=symbol_X_color if self.player_X_turns else symbol_O_color
        )
        
        score_text = f"X: {self.X_score}  |  {opponent}: {self.O_score}  |  Ties: {self.tie_score}"
        self.score_label.config(text=score_text)
    
    def draw_O(self, logical_position):
        logical_position = np.array(logical_position)
        grid_position = self.convert_logical_to_grid_position(logical_position)
        
        # Animated O drawing
        self.canvas.create_oval(
            grid_position[0] - symbol_size, grid_position[1] - symbol_size,
            grid_position[0] + symbol_size, grid_position[1] + symbol_size,
            width=symbol_thickness,
            outline=symbol_O_color,
            tags="symbol"
        )
        self.sound.play_click()
    
    def draw_X(self, logical_position):
        grid_position = self.convert_logical_to_grid_position(logical_position)
        
        # Animated X drawing
        self.canvas.create_line(
            grid_position[0] - symbol_size, grid_position[1] - symbol_size,
            grid_position[0] + symbol_size, grid_position[1] + symbol_size,
            width=symbol_thickness,
            fill=symbol_X_color,
            capstyle="round",
            tags="symbol"
        )
        
        self.canvas.create_line(
            grid_position[0] - symbol_size, grid_position[1] + symbol_size,
            grid_position[0] + symbol_size, grid_position[1] - symbol_size,
            width=symbol_thickness,
            fill=symbol_X_color,
            capstyle="round",
            tags="symbol"
        )
        self.sound.play_click()
    
    def display_gameover(self):
        if self.X_wins:
            self.X_score += 1
            text = 'X WINS!'
            color = symbol_X_color
            self.sound.play_win()
        elif self.O_wins:
            self.O_score += 1
            if self.game_mode == "ai":
                text = 'AI WINS!'
            else:
                text = 'O WINS!'
            color = symbol_O_color
            self.sound.play_win()
        else:
            self.tie_score += 1
            text = "IT'S A TIE!"
            color = green_accent
            self.sound.play_tie()
        
        # Draw winning line if exists
        if self.winning_line:
            self.draw_winning_line()
        
        # Create result overlay
        self.canvas.create_rectangle(
            0, 0, size_of_board, size_of_board,
            fill=bg_color, stipple="gray50",
            tags="gameover"
        )
        
        # Result text
        self.canvas.create_text(
            size_of_board / 2, size_of_board / 2 - 50,
            font=("Arial Black", 48, "bold"),
            fill=color,
            text=text,
            tags="gameover"
        )
        
        # Score summary
        score_summary = f"Score: X={self.X_score}  O={self.O_score}  Ties={self.tie_score}"
        self.canvas.create_text(
            size_of_board / 2, size_of_board / 2 + 30,
            font=("Arial", 18),
            fill=text_primary,
            text=score_summary,
            tags="gameover"
        )
        
        # Play again prompt
        self.canvas.create_text(
            size_of_board / 2, size_of_board / 2 + 100,
            font=("Arial", 16, "bold"),
            fill=green_accent,
            text="Click to play again",
            tags="gameover"
        )
        
        self.reset_board = True
        self.update_display()
    
    def draw_winning_line(self):
        if not self.winning_line:
            return
        
        start, end = self.winning_line
        self.canvas.create_line(
            start[0], start[1], end[0], end[1],
            width=10,
            fill=win_line_color,
            capstyle="round",
            tags="winning_line"
        )
    
    def play_again(self):
        self.canvas.delete("all")
        self.initialize_board()
        self.player_X_starts = not self.player_X_starts
        self.player_X_turns = self.player_X_starts
        self.board_status = np.zeros(shape=(3, 3))
        self.winning_line = None
        self.gameover = False
        self.update_display()
    
    def convert_logical_to_grid_position(self, logical_position):
        logical_position = np.array(logical_position, dtype=int)
        return (size_of_board / 3) * logical_position + size_of_board / 6
    
    def convert_grid_to_logical_position(self, grid_position):
        grid_position = np.array(grid_position)
        return np.array(grid_position // (size_of_board / 3), dtype=int)
    
    def is_grid_occupied(self, logical_position):
        return self.board_status[logical_position[0]][logical_position[1]] != 0
    
    def is_winner(self, player):
        player_val = -1 if player == 'X' else 1
        
        # Check rows
        for i in range(3):
            if all(self.board_status[i] == player_val):
                start = self.convert_logical_to_grid_position([i, 0])
                end = self.convert_logical_to_grid_position([i, 2])
                self.winning_line = (
                    [start[0] - symbol_size, start[1]],
                    [end[0] + symbol_size, end[1]]
                )
                return True
        
        # Check columns
        for i in range(3):
            if all(self.board_status[:, i] == player_val):
                start = self.convert_logical_to_grid_position([0, i])
                end = self.convert_logical_to_grid_position([2, i])
                self.winning_line = (
                    [start[0], start[1] - symbol_size],
                    [end[0], end[1] + symbol_size]
                )
                return True
        
        # Check diagonals
        if self.board_status[0][0] == self.board_status[1][1] == self.board_status[2][2] == player_val:
            start = self.convert_logical_to_grid_position([0, 0])
            end = self.convert_logical_to_grid_position([2, 2])
            self.winning_line = (
                [start[0] - symbol_size, start[1] - symbol_size],
                [end[0] + symbol_size, end[1] + symbol_size]
            )
            return True
        
        if self.board_status[0][2] == self.board_status[1][1] == self.board_status[2][0] == player_val:
            start = self.convert_logical_to_grid_position([0, 2])
            end = self.convert_logical_to_grid_position([2, 0])
            self.winning_line = (
                [start[0] + symbol_size, start[1] - symbol_size],
                [end[0] - symbol_size, end[1] + symbol_size]
            )
            return True
        
        return False
    
    def is_tie(self):
        return np.all(self.board_status != 0)
    
    def is_gameover(self):
        self.X_wins = self.is_winner('X')
        if not self.X_wins:
            self.O_wins = self.is_winner('O')
        
        if not self.O_wins:
            self.tie = self.is_tie()
        
        gameover = self.X_wins or self.O_wins or self.tie
        if gameover:
            self.gameover = True
        
        return gameover
    
    def ai_move(self):
        """AI makes a move using minimax algorithm"""
        if self.gameover or self.reset_board:
            return
        
        # Simple AI - finds best move
        best_move = self.get_best_move()
        if best_move:
            self.draw_O(best_move)
            self.board_status[best_move[0]][best_move[1]] = 1
            self.player_X_turns = True
            self.update_display()
            
            if self.is_gameover():
                self.display_gameover()
    
    def get_best_move(self):
        """Get the best move for AI using simple strategy"""
        # Check if AI can win
        for i in range(3):
            for j in range(3):
                if self.board_status[i][j] == 0:
                    self.board_status[i][j] = 1
                    if self.is_winner('O'):
                        self.board_status[i][j] = 0
                        return [i, j]
                    self.board_status[i][j] = 0
        
        # Check if need to block player
        for i in range(3):
            for j in range(3):
                if self.board_status[i][j] == 0:
                    self.board_status[i][j] = -1
                    if self.is_winner('X'):
                        self.board_status[i][j] = 0
                        return [i, j]
                    self.board_status[i][j] = 0
        
        # Take center if available
        if self.board_status[1][1] == 0:
            return [1, 1]
        
        # Take corners
        corners = [[0, 0], [0, 2], [2, 0], [2, 2]]
        random.shuffle(corners)
        for corner in corners:
            if self.board_status[corner[0]][corner[1]] == 0:
                return corner
        
        # Take any available space
        for i in range(3):
            for j in range(3):
                if self.board_status[i][j] == 0:
                    return [i, j]
        
        return None
    
    def click(self, event):
        if not hasattr(self, 'canvas'):
            return
        
        # Check if click is on canvas
        canvas_x = self.canvas.winfo_rootx()
        canvas_y = self.canvas.winfo_rooty()
        if not (canvas_x <= event.x_root <= canvas_x + size_of_board and
                canvas_y <= event.y_root <= canvas_y + size_of_board):
            return
        
        # Convert to canvas coordinates
        grid_position = [event.x_root - canvas_x, event.y_root - canvas_y]
        logical_position = self.convert_grid_to_logical_position(grid_position)
        
        if not self.reset_board:
            if self.game_mode == "ai" and not self.player_X_turns:
                return  # AI's turn, ignore clicks
            
            if self.player_X_turns:
                if not self.is_grid_occupied(logical_position):
                    self.draw_X(logical_position)
                    self.board_status[logical_position[0]][logical_position[1]] = -1
                    self.player_X_turns = False
                    self.update_display()
                    
                    if self.is_gameover():
                        self.display_gameover()
                    elif self.game_mode == "ai":
                        # Schedule AI move
                        self.window.after(500, self.ai_move)
            else:
                if self.game_mode == "pvp":
                    if not self.is_grid_occupied(logical_position):
                        self.draw_O(logical_position)
                        self.board_status[logical_position[0]][logical_position[1]] = 1
                        self.player_X_turns = True
                        self.update_display()
                        
                        if self.is_gameover():
                            self.display_gameover()
        else:
            # Reset for new game
            self.play_again()
            self.reset_board = False
    
    def mainloop(self):
        # Center window on screen
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'+{x}+{y}')
        
        self.window.mainloop()

# Run the game
if __name__ == "__main__":
    game = Tic_Tac_Toe()
    game.mainloop()