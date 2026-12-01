import random
import math

def get_cost(state):
    """Calculates the number of attacking pairs of queens."""
    attacks = 0
    for i in range(len(state)):
        for j in range(i + 1, len(state)):
            # Check for horizontal (same row) or diagonal attacks
            if state[i] == state[j] or abs(state[i] - state[j]) == j - i:
                attacks += 1
    return attacks

def get_neighbor(state):
    """Generates a random neighbor by moving one queen to a new row in its column."""
    neighbor = list(state)
    col = random.randint(0, 7) # Pick a random column
    new_row = random.randint(0, 7) # Pick a random new row
    
    # Ensure it actually moves to a new position
    while neighbor[col] == new_row:
        new_row = random.randint(0, 7)
        
    neighbor[col] = new_row
    return neighbor

def print_board(state, title):
    """Helper function to print the board clearly."""
    print(f"--- {title} ---")
    for row in range(8):
        line = ""
        for col in range(8):
            if state[col] == row:
                line += "Q "
            else:
                line += ". "
        print(line)
    print(f"Cost (Attacking Pairs): {get_cost(state)}\n")

def simulated_annealing():
    # 1: current <- initial state (random placement)
    current = [random.randint(0, 7) for _ in range(8)]
    print_board(current, "Initial State")
    
    # 2: T <- a large positive value
    T = 100.0
    cooling_rate = 0.99 # Used to decrease T slowly
    
    # 3: while T > 0 do (using a small threshold since T approaches 0)
    # We also stop early if we find a perfect solution (cost == 0)
    while T > 0.001 and get_cost(current) > 0:
        
        # 4: next <- a random neighbour of current
        next_state = get_neighbor(current)
        
        # 5: ΔE <- current.cost - next.cost
        # (Positive ΔE means the new state is better/has fewer attacks)
        delta_e = get_cost(current) - get_cost(next_state)
        
        # 6: if ΔE > 0 then
        if delta_e > 0:
            # 7: current <- next
            current = next_state
        # 8: else
        else:
            # 9: current <- next with probability p = e^(ΔE/T)
            probability = math.exp(delta_e / T)
            if random.random() < probability:
                current = next_state
                
        # 11: decrease T
        T *= cooling_rate
        
    # 13: return current
    return current

# Run the algorithm
final_state = simulated_annealing()
print_board(final_state, "Final State")