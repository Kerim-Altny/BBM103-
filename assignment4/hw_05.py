import os
# Custom pseudorandom number generator with a random initial seed
class PRNG:
    def __init__(self, seed=None):
        # Use a truly random seed if no seed is provided
        if seed is None:
            seed = int.from_bytes(os.urandom(4), 'big')  # Generate a random 32-bit integer
        self.state = seed

    def randint(self, low, high):
        # Simple linear congruential generator (LCG)
        self.state = (1103515245 * self.state + 12345) % (2**31)
        return low + (self.state % (high - low + 1))

# Generate logistics dataset
def generate_logistics_dataset(num_warehouses=100, max_packages=1000, seed=None):
    """Generates a logistics dataset with a random or specified seed."""
    prng = PRNG(seed)  # Initialize PRNG with the seed or a random one
    data = []
    for i in range(1, num_warehouses + 1):
        warehouse_id = f"WH-{str(i).zfill(3)}"
        priority_level = prng.randint(1, 5)
        package_count = prng.randint(0, max_packages)
        data.append([warehouse_id, priority_level, package_count])
    return data

# Save dataset to a CSV file
def save_to_csv(data, file_name):
    """Saves the dataset to a CSV file."""
    with open(file_name, "w") as file:
        # Write the header
        file.write("Warehouse_ID,Priority_Level,Package_Count\n")
        # Write each row
        for row in data:
            file.write(",".join(map(str, row)) + "\n")


######### YOUR CODE GOES HERE ---  You shoud define here two_level_sorting and the 3 sorting functions
def two_level_sorting(sort_function, dataset):
    global counter
    if not dataset: #Raise error if  dataset is empty
        raise ValueError("Dataset is empty")

    for e in range(len(dataset)): #Fix string to integer
        if type(dataset[e][1]) != int:
            dataset[e][1] = int(dataset[e][1])
        if type(dataset[e][2]) != int:
            dataset[e][2] = int(dataset[e][2])

    # Priority Level sorting by index=1
    counter = 0
    sort_pl = sort_function(dataset.copy(), index=1)
    pl_counter = counter

    # Package Count sorting by index=2
    counter = 0
    sorted_data = []
    i = 0
    while i < len(sort_pl):
        sort_pc = [sort_pl[i]]
        # Collect all items with the same value at index=1
        while i + 1 < len(sort_pl) and sort_pl[i][1] == sort_pl[i + 1][1]:
            sort_pc.append(sort_pl[i + 1])
            i += 1
        sort_pc = sort_function(sort_pc, index=2)
        sorted_data.extend(sort_pc)
        i += 1
    pc_counter = counter
    return sorted_data, pl_counter, pc_counter
### Your three sorting functions should have global variable named as counter. So do not return it.
def bubble_sort(dataset, index=1):
    global counter
    if len(dataset) <= 1:
        return dataset
    for j in range(len(dataset) - 1, 0, -1):
        for i in range(j):
            # Swap elements
            if dataset[i][index] > dataset[i + 1][index]:
                temporary = dataset[i]
                dataset[i] = dataset[i + 1]
                dataset[i + 1] = temporary
            counter += 1 #Iteration Count
    return dataset
def merge_sort(dataset, index=1):
    global counter
    if len(dataset) <= 1:
        return dataset
    mid = len(dataset) // 2 # Split the dataset
    left = merge_sort(dataset[:mid], index)  # Recursively sort the left half
    right = merge_sort(dataset[mid:], index) # Recursively sort the right half
    result = []
    l = 0
    r = 0
    while l < len(left) and r < len(right):
        if left[l][index] <= right[r][index]:
            result.append(left[l])
            l += 1
        else:
            result.append(right[r])
            counter += 1 #n_of right array is smaller than left
            r += 1
    result.extend(left[l:])
    result.extend(right[r:])
    return result
def quick_sort(dataset, index=1):
    global counter
    if len(dataset) <= 1:
        return dataset
    counter += 1 #Count recursive step

    pivot = dataset[len(dataset) // 2]# Select middle item
    smaller, larger, pivots = [], [], []
    for house in dataset:
        if house[index] < pivot[index]:
            smaller.append(house)
        elif house[index] > pivot[index]:
            larger.append(house)
        else:
            # Handle elements equal to the pivot
            if dataset.index(house) < dataset.index(pivot):
                pivots.insert(len(dataset), house) #For relative order
            else:
                pivots.append(house)
    # Recursively sort the smaller and larger groups and combine the results
    return quick_sort(smaller, index) + pivots + quick_sort(larger, index)
#########

def write_output_file(
    bubble_sorted, merge_sorted, quick_sorted,
    bubble_sort_pl_iterations, merge_sort_pl_counter, quick_sort_pl_counter,
    bubble_sort_pc_iterations, merge_sort_pc_counter, quick_sort_pc_counter,
    merge_check, quick_check
):
    """Write sorted results and comparisons to the output file."""
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as file:
        file.write("=== Bubble Sorted Results ===\n")
        # file.write(bubble_sorted.to_string() + "\n\n")
        file.write("Warehouse_ID  Priority_Level  Package_Count\n")
        file.write("-" * 40 + "\n")
        for row in bubble_sorted:
            file.write(f"{row[0]:<12}  {row[1]:<14}  {row[2]:<13}\n")
        file.write("\n")
        file.write("=== Comparison Results ===\n")
        if merge_check:
            file.write("Merge and Bubble sorts are identical.\n")
        else:
            file.write("Merge and Bubble sorts differ.\n")
        
        if quick_check:
            file.write("Quick and Bubble sorts are identical.\n")
        else:
            file.write("Quick and Bubble sorts differ.\n")
        
        file.write("\n=== Sort Performance Metrics ===\n")
        file.write(f"Bubble priority sort iteration count: {bubble_sort_pl_iterations}\n")
        file.write(f"Merge priority sort n_of right array is smaller than left: {merge_sort_pl_counter}\n")
        file.write(f"Quick priority sort recursive step count: {quick_sort_pl_counter}\n\n")
        
        file.write(f"Bubble package count sort iteration count: {bubble_sort_pc_iterations}\n")
        file.write(f"Merge package count n_of right array is smaller than left: {merge_sort_pc_counter}\n")
        file.write(f"Quick package count sort recursive step count: {quick_sort_pc_counter}\n")
    print(f"Results written to {OUTPUT_FILE}")
    
if __name__ == "__main__":
    # File paths and dataset size
    # Specify paths for input and output files
    INPUT_FILE = "hw05_input.csv"   # Path where the generated dataset will be saved
    OUTPUT_FILE = "hw05_output.txt"  # Path where the sorted results and metrics will be saved
    SIZE = 100  # Number of warehouses in the dataset

    # Generate the dataset
    dataset = generate_logistics_dataset(SIZE, max_packages=100)  # Generate a dataset with SIZE warehouses and max_packages packages
    # Save the generated dataset to the input file
    save_to_csv(dataset, INPUT_FILE)
    
    
    ###############################################################################################################
    # Perform sorting and counting operations
    # Sort using Bubble Sort and count iterations for Priority Level (_pl_) and Package Count (_pc_)
    bubble_sorted, bubble_sort_pl_iterations, bubble_sort_pc_iterations = two_level_sorting(bubble_sort, dataset)
    # Sort using Merge Sort and count recursive steps for Priority Level and Package Count
    merge_sorted, merge_sort_pl_counter, merge_sort_pc_counter = two_level_sorting(merge_sort, dataset)
    
    # Sort using Quick Sort and count recursive steps for Priority Level and Package Count
    quick_sorted, quick_sort_pl_counter, quick_sort_pc_counter = two_level_sorting(quick_sort, dataset)
    ###############################################################################################################
    
    
    # Comparisons
    # Check if Merge Sort results match Bubble Sort results
    merge_check = merge_sorted == bubble_sorted

    # Check if Quick Sort results match Bubble Sort results
    quick_check = quick_sorted == bubble_sorted

    # Write results and metrics to the output file
    write_output_file(
        bubble_sorted, merge_sorted, quick_sorted,
        bubble_sort_pl_iterations, merge_sort_pl_counter, quick_sort_pl_counter,
        bubble_sort_pc_iterations, merge_sort_pc_counter, quick_sort_pc_counter,
        merge_check, quick_check
    )


   
