from config import DIMENSION


class Board:
    def __init__(self):
        self.grid = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wP", "wP", "wP", "wP", "wP", "wP", "wP", "wP"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
        ]


        # Castling flags
        self.wks = True
        self.wqs = True
        self.bks = True
        self.bqs = True

    def get_piece(self, position):
        row, col = position
        return self.grid[row][col]

    def is_empty(self, position):
        return self.get_piece(position) == "--"
    

    def is_promotion_move(self, start, end) -> bool:
        piece = self.get_piece(start)
        if len(piece) < 2 or piece[1] != "P":
            return False

        color = piece[0]
        end_row, _ = end
        promotion_row = 0 if color == "w" else DIMENSION - 1

        return end_row == promotion_row

    def move(self, start, end):
        piece = self.get_piece(start)
        end_row, end_col = end
        start_row, start_col = start
        is_promotion = self.is_promotion_move(start, end)

        # Toggle castling flags before modifying the grid
        self._update_castling_rules(start, end)

        self.grid[end_row][end_col] = piece
        self.grid[start_row][start_col] = "--"
        
        if is_promotion:
            color = piece[0]
            #valid_choices = {"Q", "R", "N", "B"}
            #chosen_piece = promotion_piece.upper() if promotion_piece.upper() in valid_choices else "Q"
            self.grid[row][col] = f"{color}Q"

        if piece[1] == "K" and abs(end_col - start_col) == 2:
            # Kingside: rook moves h-file to f-file
            # Queenside: rook moves a-file to d-file
            if end_col > start_col:
                rook_start_col = 7
                rook_end_col = 5
            else:
                rook_start_col = 0
                rook_end_col = 3

            self.grid[end_row][rook_end_col] = self.grid[end_row][rook_start_col]
            self.grid[end_row][rook_start_col] = "--"

        if is_promotion:
            color = piece[0]
            #valid_choices = {"Q", "R", "N", "B"}
            #chosen_piece = promotion_piece.upper() if promotion_piece.upper() in valid_choices else "Q"
            self.grid[end_row][end_col] = f"{color}Q"

    def find_king(self, color):
        '''Takes in parameter color and returns tuple of where that king is.'''
        for row in range(DIMENSION):
            for col in range(DIMENSION):
                if self.grid[row][col] == f"{color}K":
                    return(row,col)

        return None

    def is_square_attacked(self, square, by_color):
        for row in range(DIMENSION):
            for col in range(DIMENSION):
                piece = self.grid[row][col]

                if piece != "--" and piece[0] == by_color:
                    if self.is_valid_move((row, col), square):
                        return True

        return False

    def is_in_check(self, color):
        king_position = self.find_king(color)
        opponent = "b" if color == "w" else "w"
        return self.is_square_attacked(king_position, opponent)

    def is_legal_move(self, start, end) -> bool:
        """
        Determine whether a move is fully legal, including king safety.

        A move is legal if it follows the piece's movement rules (as checked by
        is_valid_move) and does not leave the moving player's own king in check.
        The move is simulated on the board, tested for check, and then undone, so
        the board state is unchanged when this method returns.

        Args:
            start (tuple[int, int]): (row, col) of the piece to move.
            end (tuple[int, int]): (row, col) of the destination square.

        Returns:
            bool: True if the move is legal, False if the start square is empty,
            the piece cannot move that way, or the move would leave (or keep) the
            mover's king in check.

        Note:
            Uses is_valid_move for movement rules only, and is_in_check for king
            safety. Do not call this from is_square_attacked, as that would cause
            infinite recursion.
        """

        start_row, start_col = start
        end_row, end_col = end

        piece = self.grid[start_row][start_col]

        if piece == "--":
            return False

        color = piece[0]

        is_castling = (
            piece[1] == "K"
            and start_row == end_row
            and abs(end_col - start_col) == 2
        )

        # Piece-movement rules (no king-safety check here)
        if is_castling:
            if not self._can_castle(start, end):
                return False
        elif not self.is_valid_move(start, end):
            return False

        captured = self.grid[end_row][end_col]

        old_rights = (
            self.wks,
            self.wqs,
            self.bks,
            self.bqs
        )

        # Save rook position if castling
        if is_castling:
            rook_start_col = 7 if end_col == 6 else 0
            rook_end_col = 5 if end_col == 6 else 3
            rook_piece = self.grid[start_row][rook_start_col]

        # Simulate the move
        self.move(start, end)

        # Checks king safety
        leaves_king_in_check = self.is_in_check(color)

        # Undo the move
        self.grid[start_row][start_col] = piece
        self.grid[end_row][end_col] = captured

        # Undo rook movement
        if is_castling:
            # noinspection unbound-local-variable
            self.grid[start_row][rook_start_col] = rook_piece

            # noinspection unbound-local-variable
            self.grid[start_row][rook_end_col] = "--"


        # Restore castling rights
        (
            self.wks,
            self.wqs,
            self.bks,
            self.bqs
        ) = old_rights

        return not leaves_king_in_check


    def has_legal_move(self, color: str) -> bool:
        for start_row in range(DIMENSION):
            for start_col in range(DIMENSION):
                start = (start_row, start_col)
                piece = self.get_piece(start)

                if piece == "--" or piece[0] != color:
                    continue

                for end_row in range(DIMENSION):
                    for end_col in range(DIMENSION):
                        if self.is_legal_move(start, (end_row, end_col)):
                            return True

        return False


    def is_checkmate(self, color) -> bool:
        return self.is_in_check(color) and not self.has_legal_move(color)

    def is_stalemate(self, color) -> bool:
        return not self.is_in_check(color) and not self.has_legal_move(color)

    def _update_castling_rules(self, start, end):
        piece = self.get_piece(start)

        # King moves -> lose both rights for that color
        if piece == "wK":
            self.wks = self.wqs = False

        elif piece == "bK":
            self.bks = self.bqs = False

        corner_flags = {
            (7, 7): "wks",
            (7, 0): "wqs",
            (0, 7): "bks",
            (0, 0): "bqs"
        }

        # Moving from a corner rook square or capturing on a corner rook square revokes that flag
        for square in (start, end):
            if square in corner_flags:
                setattr(self, corner_flags[square], False)

    def _can_castle(self, start, end) -> bool:
        row, col = start
        end_row, end_col = end

        piece = self.get_piece(start)

        if piece not in ("wK", "bK"):
            return False

        if row != end_row or col != 4:
            return False

        color = piece[0]
        opponent = "b" if color == "w" else "w"

        kingside = end_col == 6
        queenside = end_col == 2

        if not(kingside or queenside):
            return False

        # Check castling rules
        if color == "w":
            allowed = self.wks if kingside else self.wqs
        else:
            allowed = self.bks if kingside else self.wqs

        if not allowed:
            return False

        # Make sure the correct rook exists
        rook_col = 7 if kingside else 0

        if self.grid[row][rook_col] != f"{color}R":
            return False

        # Checks empty squares
        squares = [5, 6] if kingside else [1, 2, 3]

        for s in squares:
            if self.grid[row][s] != "--":
                return False

        # King cannot castle pass through an attacked square
        transit_col = 5 if kingside else 3

        if self.is_square_attacked((row, transit_col), opponent):
            return False

        return True

    def is_valid_move(self, start, end) -> bool:
        """
        Check whether a move follows the movement rules of the piece being moved.

        This validates piece geometry and path blocking only. It does NOT check
        whether the move would leave the mover's own king in check; use
        is_legal_move for that. This method is also used by is_square_attacked,
        so it must not call is_in_check (that would cause infinite recursion).
        """
        start_row, start_col = start
        end_row, end_col = end

        piece = self.grid[start_row][start_col]
        target = self.grid[end_row][end_col]

        if start == end:
            return False

        # Makes sure the piece is not capturing its own color.
        if target != "--" and piece[0] == target[0]:
            return False

        piece_color = piece[0]
        piece_type = piece[1]

        row_diff = end_row - start_row
        col_diff = end_col - start_col

        # --- ROOK RULES ---
        if piece_type == 'R':
            if row_diff != 0 and col_diff != 0:
                return False

            # Check for path blocking.
            if piece_type == 'R':
                if row_diff != 0 and col_diff != 0:
                    return False

                # Check for path blocking.
                if row_diff == 0:
                    # Horizontal movement
                    step = 1 if col_diff > 0 else -1

                    for c in range(start_col + step, end_col, step):
                        if self.grid[start_row][c] != "--":
                            return False

                elif col_diff == 0:
                    # Vertical movement
                    step = 1 if row_diff > 0 else -1

                    for r in range(start_row + step, end_row, step):
                        if self.grid[r][start_col] != "--":
                            return False


        # --- BISHOP RULES ---
        elif piece_type == "B":
            # Checks that the bishop is moving only diagonally
            if abs(col_diff) != abs(row_diff):
                return False

            # Check for path blocking (step diagonally in both row and col directions)
            row_step = 1 if row_diff > 0 else -1
            col_step = 1 if col_diff > 0 else -1

            curr_row, curr_col = start_row + row_step, start_col + col_step

            # Goes through all the steps of the bishop rules and validates that the piece did not hop over any pieces.
            while (curr_row, curr_col) != (end_row, end_col):
                if self.grid[curr_row][curr_col] != "--":
                    return False

                curr_row += row_step
                curr_col += col_step

            return True

        # --- PAWN RULES ---
        elif piece_type == "P":
            direction = -1 if piece_color == "w" else 1
            start_row_base = 6 if piece_color == "w" else 1

            # Move forward one square
            if col_diff == 0 and row_diff == direction and target == "--":
                return True

            # Move forward two squares (initial move)
            if col_diff == 0 and row_diff == 2 * direction and start_row == start_row_base and target == "--":
                intermediate_row = start_row + direction
                if self.grid[intermediate_row][start_col] != "--":
                    return False

                return True

            # Pawn captures diagonally
            if abs(col_diff) == 1 and row_diff == direction and target != "--":
                return True

            return False

        # --- QUEEN RULES ---
        elif piece_type == "Q":
            # Must move either straight (rook-like) or diagonally (bishop-like)
            is_straight = (row_diff == 0 or col_diff == 0)
            is_diagonal = (abs(row_diff) == abs(col_diff))

            if not is_straight and not is_diagonal:
                return False

            row_step = 1 if row_diff > 0 else (-1 if row_diff < 0 else 0)
            col_step = 1 if col_diff > 0 else (-1 if col_diff < 0 else 0)

            curr_row, curr_col = start_row + row_step, start_col + col_step
            while (curr_row, curr_col) != (end_row, end_col):
                if self.grid[curr_row][curr_col] != "--":
                    return False

                curr_row += row_step
                curr_col += col_step

            return True

        # --- KNIGHT RULES ---
        elif piece_type == "N":
            is_l_shape = (abs(row_diff) == 2 and abs(col_diff) == 1) or (abs(row_diff) == 1 and abs(col_diff) == 2)

            if not is_l_shape:
                return False

            return True

        # Added king rules.

        elif piece_type == "K":
            if max(abs(row_diff), abs(col_diff)) != 1:
                return False
            return True

        return True
