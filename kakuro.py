from copy import copy, deepcopy
import sys

class Grid():

    def __init__(self, grid_inp):
        print(type(grid_inp))
        self.grid = self.comprehend_grid(grid_inp)
        self.set_partitions()


    def __str__(self):
        out = ""
        for i, row in enumerate(self.grid):
            out += "\n"
            for j, tile in enumerate(row):
                if type(tile).__name__ == "Tile":
                    out += ". "
                elif type(tile).__name__ == "Cell":
                    out += str(tile.value) + " "
        return out

    def get_tile(self, r, c):
        return self.grid[r][c]


    def equals(self, g):
        this_grid = self.grid
        other_grid = g.grid
        for i, row in enumerate(this_grid):
            for j, this_tile in enumerate(row):

                other_tile = other_grid[i][j]

                if type(this_tile) != type(other_tile):
                    return False

                # Tiles are the same if their partitions match
                if type(this_tile).__name__ == "Tile":
                    if any((this_tile.d_partitions != other_tile.d_partitions, this_tile.r_partitions != other_tile.r_partitions)):
                        return False

                # Cells are the same if their notes match
                if type(this_tile).__name__ == "Cell":
                    if this_tile.notes != other_tile.notes:
                        return False
        return True


    def logic_solve(self):
        while True:
            old_grid = deepcopy(self)
            self.update_notes()
            self.update_partitions()
            if self.equals(old_grid):
                break


    # This function takes a rectangular grid containing rows of strings (2D list).
    # A string of the form "nbm" for numbers n, m will give a Tile with values
    # down = n, right = m.
    # A string that doesn't contain exactly one "b" will give an empty Cell.
    def comprehend_grid(self, grid_inp):

        # Output is comprehended grid, containing only Tiles and Cells.
        out = []


        # Iterate over rows
        for i, row in enumerate(grid_inp):

            # Add a new row, then iterate over strings in row input.
            out.append([])
            for j, tile in enumerate(row):

                # Number on left of b is down value, other one is right value.
                info = grid_inp[i][j].split("b")

                # Happens if there is exactly one b in input string.
                if len(info) == 2:
                    # Allow "b" or "b12" or "28b".
                    if info[0] == "":
                        info[0] = "0"
                    if info[1] == "":
                        info[1] = "0"
                    # Create tile.
                    new_cell = Tile(down = int(info[0]), right = int(info[1]))

                # Else case is create an empty cell.
                else:
                    new_cell = Cell()

                # Add tile to row.
                out[-1].append(new_cell)

        return out


    # Assign every tile its right/down strip/partitions.
    def set_partitions(self):
        grid = self.grid
        for r, row in enumerate(grid):
            for c, tile in enumerate(row):

                # Check that it's a Tile (not a Cell)
                if type(tile).__name__ == "Tile":

                    # Gives easy access to down/right strip/partitions for solving.
                    tile.d_strip = down_strip(grid, r, c)
                    tile.r_strip = right_strip(grid, r, c)

                    # Error if we don't check these conditions.
                    if len(tile.d_strip) > 0:
                        tile.d_partitions = kakuro_partitions(tile.down, len(tile.d_strip))

                    if len(tile.r_strip) > 0:
                        tile.r_partitions = kakuro_partitions(tile.right, len(tile.r_strip))


    def update_notes(self):
        for row in self.grid:
            for tile in row:
                if type(tile).__name__ == "Tile":
                    tile.update_notes()

    def update_partitions(self):
        for row in self.grid:
            for tile in row:
                if type(tile).__name__ == "Tile":
                    tile.update_partitions()


    def show(self):
        out = ""
        for i, row in enumerate(self.grid):
            out += "\n"
            for j, tile in enumerate(row):
                if type(tile).__name__ == "Tile":
                    out += ". "
                elif type(tile).__name__ == "Cell":
                    out += str(tile.value) + " "
        print(out)



# Tiles give information about strips of cells.
class Tile():
    def __init__(self, down : int = 0, right : int = 0):
        super().__init__()

        # Values
        self.down = down
        self.right = right

        # If they exist, these are set by the external set_partitions() function.
        # This function is called at the end of grid comprehension.
        self.d_partitions = []
        self.r_partitions = []
        self.d_strip = []
        self.r_strip = []


    def info(self):
        return (self.down, self.d_partitions, self.right, self.r_partitions)


    def update_notes(self):
        # Without this, all notes are obliterated in the 0 case.
        if self.down != 0:
            self.update_strip_notes(self.d_strip, self.d_partitions)
        if self.right != 0:
            self.update_strip_notes(self.r_strip, self.r_partitions)


    def update_strip_notes(self, strip, partitions):
        # Construct a list of all notes that appear in some partition.
        valid_notes = []
        for p in partitions:
            valid_notes += p
        valid_notes = list(set(valid_notes))


        # Update notes of each cell.
        for cell in strip:

            # Keep only valid notes
            new_notes = list(set(cell.notes) & set(valid_notes))
            cell.notes = new_notes

            # If there's only one note left, set the cell's value, then update.
            # Also remove that note from other cells in the strip.
            if len(cell.notes) == 1:
                cell.value = cell.notes[0]
                for c in strip:
                    if c != cell and cell.notes[0] in c.notes:
                        c.notes.remove(cell.notes[0])


    def update_partitions(self):
        if self.down != 0:
            self.d_partitions = self.valid_partitions(self.d_strip, self.d_partitions)
        if self.right != 0:
            self.r_partitions = self.valid_partitions(self.r_strip, self.r_partitions)


    def valid_partitions(self, strip, partitions):
        # Keep track of valid partitions.
        valid_partitions = []
        for partition in partitions:
            if is_valid_partition(partition, strip):
                valid_partitions.append(partition)

        # Update partitions.
        return(valid_partitions)


    # Applies pairs, triples, singles rules for d and r strips
    def choices_rule(self):
        for strip in [self.r_strip, self.d_strip]:
            cs = choices(strip)
            for choice in cs:
                choice_notes = []
                for cell in choice:
                    choice_notes += cell.notes
                choice_notes = list(set(choice_notes))
                if len(choice) == len(choice_notes):
                    for c in strip:
                        if c not in choice:
                            for note in choice_notes:
                                if note in c.notes:
                                    c.notes.remove(note)


# Cells are where the player can enter numbers.
class Cell():
    def __init__(self):
        self.notes = [1,2,3,4,5,6,7,8,9]
        self.value = 0


def backtrack_solve(grid):
    grid.logic_solve()
    stack = [grid]

    while stack != []:
        g = stack.pop()

        if get_next_cell_pos(g) == None:
            return g

        r, c = get_next_cell_pos(g)
        cell = g.grid[r][c]

        # No notes in a cell means a contradiction is found
        if cell.notes == []:
            continue

        #
        for n in cell.notes:
            new_grid = deepcopy(g)
            new_grid.grid[r][c].notes = [n]
            new_grid.logic_solve()
            stack.append(new_grid)

    return None


# This one works good. Excellent stuff.
def kakuro_partitions(n, l, prev = 0):

    # Find range of values that the next could be
    # Must exceed all previous
    rng = [i for i in range(prev + 1, 11 - l)]


    if l == 1:
        if n in rng:
            return [[n]]
        else:
            return []

    # What is the range of values that can be taken by out[0]?
    # prev + 1 to 9
    out = []
    for next_value in rng:
        next_values = kakuro_partitions(n - next_value, l - 1, next_value)
        for nv in next_values:
            out.append([next_value] + nv)
    return out


# This recursive function returns a list of choices of items.
def choices(items):
    if items == []:
        return []

    if len(items) == 1:
        return([[], items])

    else:
        next_items = copy(items)
        item = next_items.pop()
        out = choices(next_items)
        new = []
        for c in out:
            new.append(c + [item])
        return out + new


# The rule says, "any choice of c cells must contain at least c distinct notes from p"
def is_valid_partition(partition, cells):
    for choice in choices(cells):
        choice_notes = []
        for cell in choice:
            for note in cell.notes:
                if note in partition:
                    choice_notes.append(note)

        choice_notes = list(set(choice_notes))
        if len(choice_notes) < len(choice):
            return False
    return True


# Returns the strip of cells going down from a tile in the given grid.
def down_strip(g, r, c):
    out = []
    r +=1
    if r >= len(g):
        return out
    current = g[r][c]
    while type(current).__name__ == "Cell":
        out.append(current)
        r += 1
        if r >= len(g):
            break
        current = g[r][c]
    return out

# Returns the strip of cells going right from a tile in the given grid.
def right_strip(g,r,c):
    out = []
    c += 1
    if c >= len(g):
        return out
    current = g[r][c]
    while type(current).__name__ == "Cell":
        out.append(current)
        c += 1
        if c >= len(g[r]):
            break
        current = g[r][c]
    return out


# Returns the position of the cell with the fewest notes.
def get_next_cell_pos(g):
    grid = g.grid
    current_cell = None
    current_cell_pos = None
    for i, row in enumerate(grid):
        for j, cell in enumerate(row):
            if type(cell).__name__ == "Cell":
                if len(cell.notes) != 1:
                    if current_cell == None or len(current_cell.notes) > len(cell.notes):
                        current_cell = cell
                        current_cell_pos = (i,j)
    return current_cell_pos


# Some grid examples.

grid = Grid([
    ["0b0", "4b0", "22b0", "0b0", "16b0", "3b0"],
    ["0b3", "", "", "16b6", "", ""],
    ["0b18", "", "", "", "", ""],
    ["0b0", "17b23", "", "", "", "14b0"],
    ["0b9", "", "", "b6", "", ""],
    ["0b15", "", "", "0b12", "", ""]
                        ])


# Example from The Times 07/11/2025.
# grid = Grid([
#     ["b", "b", "31b", "24b", "b", "7b", "20b", "b", "6b", "19b", "b"],
#     ["b", "b8", "", "", "12b15", "", "", "17b12", "", "", "10b"],
#     ["b", "11b45", "", "", "", "", "", "", "", "", ""],
#     ["b25", "", "", "", "", "4b9", "", "", "6b3", "", ""],
#     ["b17", "", "", "b", "9b10", "", "", "15b11", "", "", ""],
#     ["b10", "", "", "11b3", "", "", "7b7", "", "", "34b", "7b"],
#     ["b", "21b", "20b11", "", "", "24b11", "", "", "b12", "", ""],
#     ["b12", "", "", "", "6b13", "", "", "9b", "24b10", "", ""],
#     ["b10", "", "", "3b4", "", "", "6b20", "", "", "", ""],
#     ["b45", "", "", "", "", "", "", "", "", "", "b"],
#     ["b", "b11", "", "", "b13", "", "", "b16", "", "", "b"]
#     ])


# grid = Grid([
#     ["b","b","17b","5b","10b","b","24b","10b","29b","b"],
#     ["b", "8b8", "", "", "", "b15", "", "", "", "23b"],
#     ["b12", "", "", "", "", "29b28", "", "", "", ""],
#     ["b14", "", "", "5b", "4b32", "", "", "", "", ""],
#     ["b19", "", "", "", "", "", "9b", "4b16", "", ""],
#     ["b", "6b", "23b17", "", "", "", "", "", "11b", "20b"],
#     ["b8", "", "", "13b", "6b17", "", "", "", "", ""],
#     ["b29", "", "", "", "", "", "5b", "14b5", "", ""],
#     ["b12", "", "", "", "", "b26", "", "", "", ""],
#     ["b", "b7", "", "" ,"" , "b10", "", "", "", "b"]
#     ])


print("Program start")
grid.show()
while True:
    ui = input("N for notes, P for partitions, B for backtrack solve, E for end")
    if ui == "N":
        grid.update_notes()
        grid.show()
    if ui == "P":
        grid.update_partitions()
        grid.show()
    if ui == "B":
        print(backtrack_solve(grid))
        grid.show()
    if ui == "E":
        break
