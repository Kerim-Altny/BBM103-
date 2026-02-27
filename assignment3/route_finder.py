import sys

#-------------------Function----------------#

def cheapest_route(cost_list, field):
    length = len(field)
    width = len(field[0])
    cost1, cost2, cost3 = int(cost_list[0]), int(cost_list[1]), int(cost_list[2])
    total_cost = 0
    min_cost = [float('inf')]
    best_path = []  # Save cheapest path
    memo = {}  # Memoization dictionary to save previous results

    # Recursive function to find the cheapest route
    def best_route(x, y, paths, total_cost):
        directions = [(0, 1), (-1, 0), (1, 0), (0, -1)]  # Right, Up, Down, Left
        corner = [(1, 1), (-1, 1), (1, -1), (-1, -1)]    # Diagonal locations
        neighbor = [(0, -1), (0, 1), (-1, 0), (1, 0)]    # Horizontal, Vertical locations

        neighbor_exist = False
        corner_exist = False

        for step_x, step_y in neighbor:  # Check for "0" neighbors
            if 0 <= x + step_x < length and 0 <= y + step_y < width:
                if field[x + step_x][y + step_y] == 0:
                    neighbor_exist = True
        
        for step_x, step_y in corner:  # Check for "0" corners
            if 0 <= x + step_x < length and 0 <= y + step_y < width:
                if field[x + step_x][y + step_y] == 0:
                    corner_exist = True

        if total_cost >= min_cost[0]:
            return

        # Base case: If we're out of field or current cell is blocked or visited cell
        elif x < 0 or x >= length or y < 0 or y >= width or field[x][y] == 0 or field[x][y] == -1:
            return

        elif (x, y, total_cost) in memo:  # Memoization to avoid reprocessing the same path
            return memo[(x, y, total_cost)]

        else:
            save_field = field[x][y]  # Save original value and mark as visited
            field[x][y] = -1
            paths.append((x, y))  # Add the current position to the path

            if y == width - 1:  # For last cell
                # Add costs
                if neighbor_exist:
                    total_cost += cost3
                elif corner_exist:
                    total_cost += cost2
                else:
                    total_cost += cost1
                
                if total_cost < min_cost[0]:  # Update best path and min cost
                    min_cost[0] = total_cost
                    best_path.clear()
                    best_path.extend(paths)
                
                field[x][y] = save_field  # Backtrack
                backtrack = paths[:-1]
                paths.clear()
                paths.extend(backtrack)
                memo[(x, y, total_cost)] = min_cost[0]
                return
            
            # Add costs for intermediate cells
            if neighbor_exist:
                total_cost += cost3
            elif corner_exist:
                total_cost += cost2
            else:
                total_cost += cost1

            # Recursively explore all four directions
            for step_x, step_y in directions:
                best_route(x + step_x, y + step_y, paths, total_cost)

            field[x][y] = save_field  # Backtrack
            backtrack = paths[:-1]
            paths.clear()
            paths.extend(backtrack)
            memo[(x, y, total_cost)] = min_cost[0]

    # Start recursive search from all possible starting points
    for i in range(length):
        if field[i][0] == 1:
            best_route(i, 0, [], total_cost)

    # If no valid path is found, return message
    if min_cost[0] == float('inf'):
        return "There is no possible route!", field
    
    # Mark the best path
    for x, y in best_path:
        field[x][y] = 'X'
        
    return min_cost[0], field


#------------------------------------------------#

def main():
    if len(sys.argv) < 3:
        print("Usage: python script.py <input_file> <output_file>")
        return

    with open(sys.argv[1], "r") as input_file:
        lines = input_file.readlines()
        cost_list = lines[0].strip().split()
        field = []
        for line in lines[1:]:  # Field list
            field.append([int(val) for val in line.strip().split()])

    cost, best_route_field = cheapest_route(cost_list, field)

    with open(sys.argv[2], "w") as output:
        if cost == "There is no possible route!":
            output.write(cost)
        else:
            output.write(f"Cost of the route: {cost}\n")
            for i, row in enumerate(best_route_field):  # Print field with 'X'
                for j, value in enumerate(row):
                    output.write(str(value))
                    if j != len(row) - 1:
                        output.write(" ")
                if i != len(best_route_field) - 1:
                    output.write("\n")


#----------------------------------------------#

if __name__ == "__main__":
    main()