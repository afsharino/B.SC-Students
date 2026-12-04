from __future__ import annotations

class Othello:
    def __init__(self, board: list, current_player: int = 1):
        self.board = [row[:] for row in board]
        self.rows = len(board)
        self.cols = len(board[0])
        self.current_player = current_player
        self.num_black = sum(row.count(1) for row in self.board)
        self.num_white = sum(row.count(2) for row in self.board)
        
    def actions(self, player: int | None = None) -> list:
        """The set of legal moves in given state."""
        # List of available actions 
        list_of_actions = []
        
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] == 0:
                    captured = self.get_captured_tiles(row, col, player)
                    if captured:
                        list_of_actions.append(((row, col), len(captured)))
        return list_of_actions
    
    def get_captured_tiles(self, row: int, col: int, player: int | None = None) -> list:
        """get captured tiles in all 8 direction"""
        player = self.current_player if player is None else player
        captured = []
        
        for row_offset, col_offset in [(0, 1), (0, -1), (1, 0), (-1, 0),
                                       (1, 1), (1, -1), (-1, 1), (-1, -1)]:
            captured.extend(self.get_captured_tiles_in_direction(row, col, row_offset, col_offset, player))
        
        return captured
    
    def get_captured_tiles_in_direction(self, row: int, col: int, row_offset: int, col_offset: int,
                                        player: int | None = None) -> list:
        """Get captured tiles in one direction."""
        player = self.current_player if player is None else player
        captured = []
        
        row += row_offset
        col += col_offset
        
        while not self.is_out_of_bound(row, col):
            if self.board[row][col] == 0:
                return []
            
            if self.board[row][col] == player:
                return captured
            
            captured.append((row, col))
            
            row += row_offset
            col += col_offset
            
        return []
    
    def is_out_of_bound(self, row, col):
        """Return False if the given position is on the board, True otherwise"""
        return not (0 <= row < self.rows and 0 <= col < self.cols)
    
    def make_move(self, move: tuple | None) -> None:
        """Apply a legal move, or pass when only the opponent can move."""
        if move is None:
            if self.actions() or not self.actions(3 - self.current_player):
                raise ValueError("A pass requires no legal move and an opponent who can move.")
        else:
            (row, col), num_captured = move
            if self.is_out_of_bound(row, col) or self.board[row][col] != 0:
                raise ValueError("A move must target an empty square on the board.")
            captured = self.get_captured_tiles(row, col)
            if not captured or len(captured) != num_captured:
                raise ValueError("A legal move must capture the stated number of tiles.")

            self.board[row][col] = self.current_player
            for r, c in captured:
                self.board[r][c] = self.current_player

            if self.current_player == 1:
                self.num_black += 1 + len(captured)
                self.num_white -= len(captured)
            else:
                self.num_white += 1 + len(captured)
                self.num_black -= len(captured)

        self.current_player = 3 - self.current_player

    def successor(self, move: tuple | None) -> Othello:
        """Return the result of a move without changing this state."""
        new_game = Othello(self.board, self.current_player)
        new_game.make_move(move)
        return new_game

    def is_terminal(self) -> bool:
        """Return whether both players have no legal moves."""
        return (self.num_black + self.num_white == self.rows * self.cols
                or (not self.actions() and not self.actions(3 - self.current_player)))

    def utility(self) -> int:
        """Defines the final numeric value to player when the game ends in terminal state"""
        if self.num_black == self.num_white:
            return 0
        return 1 if self.num_black > self.num_white else -1
    
    def is_cut_off(self, depth: int, depth_limit: int) -> bool:
        """Returns True if the search should be terminated at the current depth, False otherwise."""
        return depth >= depth_limit or self.is_terminal()

    def heuristic(self) -> float:
        """Estimate the position from Black's perspective."""
        corners = [
            self.board[0][0], self.board[0][-1],
            self.board[-1][0], self.board[-1][-1],
        ]
        corner_difference = corners.count(1) - corners.count(2)
        score = self.num_black - self.num_white + 2 * corner_difference
        # Keep terminal wins and losses stronger than any estimated position.
        return score / (self.rows * self.cols + 2 * len(corners) + 1)

    def __str__(self) -> str:
        """Print board"""
        counter = 0
        s = "  0  1  2  3  4  5  6  7  \n"
        for row in self.board:
            s += f"{counter}"
            for cell in row:
                s += " ● " if cell == 1 else " ○ " if cell == 2 else " - "
            s += "\n"
            counter += 1
        return s