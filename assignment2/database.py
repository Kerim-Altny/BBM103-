from sys import argv

#------------------------Functions------------------------#

def create_table(words, database):
    table_name = words[1]
    columns = words[2].strip().split(",")
    database[table_name] = {"columns": columns, "rows": []}  # Add new table with columns and empty list of rows
    
    print(f"Table '{table_name}' created with columns: {columns}")
    print(f"{55 * '#'}", end="")


def insert(words, database):
    table_name = words[1]
    data = words[2].split(",")
    
    try:
        table = database[table_name]
        columns = table["columns"]
        rows = {columns[i]: data[i].strip() for i in range(len(columns))}  # Match columns to rows
        table["rows"].append(rows)
        
        print(f"Inserted into '{table_name}': {tuple(data)}\n")
        print_table(table_name, table)
    except KeyError:
        print(f"Table {table_name} not found")
        print(f"Inserted into '{table_name}': {tuple(data)}")
    
    print(f"{55 * '#'}", end="")


def select(words, database):
    table_name = words[1]
    data = words[2].split("WHERE")
    conditions = clean_condition(data[1].strip()) if len(data) > 1 else {}  # Edit condition dictionary
    
    if data[0].strip() == "*":
        selected_columns = database.get(table_name, {}).get("columns", [])  # Select all columns
    else:
        selected_columns = data[0].strip().split(",")
        
    try:
        table = database[table_name]
        miss_columns = [col for col in selected_columns if col not in table["columns"]]  # Check for missing columns
        miss_conditions = [key for key in conditions.keys() if key not in table["columns"]]  # Check for missing conditions
        
        if miss_columns:
            raise ValueError(f"Column {', '.join(miss_columns)} does not exist")
        if miss_conditions:
            raise ValueError(f"Column {', '.join(miss_conditions)} does not exist")
        if selected_columns is None:
            selected_columns = table["columns"]
            
        rows = match_rows(table, conditions)  # Matching rows with table
        results = [tuple(row[col] for col in selected_columns) for row in rows]  # Only selected keys
        
        print(f"Condition: {conditions}")
        print(f"{'Select result from'} '{table_name}': {results}")
    except KeyError:
        print(f"Table {table_name} not found")
        print(f"Condition: {conditions}")
        print(f"{'Select result from'} '{table_name}': {None}")
    except ValueError as e:
        print(str(e))
        print(f"Condition: {conditions}")
        print(f"{'Select result from'} '{table_name}': {None}")
        
    print(f"{55 * '#'}", end="")


def update(words, database):
    table_name = words[1]
    updates, condition = words[2].split("WHERE")
    updates = clean_condition(updates.strip())  # Edit updates dictionary
    conditions = clean_condition(condition.strip())  # Edit conditions dictionary
    
    print(f"Updated '{table_name}' with {updates} where {conditions}")
    table = None
    
    try:
        table = database[table_name]
        rows = match_rows(table, conditions)  # Matching rows with table
        miss_updates = [col for col in updates if col not in table["columns"]]  # Check for missing columns
        miss_conditions = [key for key in conditions if key not in table["columns"]]  # Check for missing conditions
        
        if miss_updates:
            raise ValueError(f"Column {', '.join(miss_updates)} does not exist")
        if miss_conditions:
            raise ValueError(f"Column {', '.join(miss_conditions)} does not exist")
            
        counter = 0
        for row in rows:
            for key, value in updates.items():
                row[key] = value  # Update row
                counter += 1
                
        print(f"{counter} rows updated.\n")
        print_table(table_name, table)
    except KeyError:
        print(f"Table {table_name} not found")
        print("0 rows updated.")
    except ValueError as e:
        print(str(e))
        print("0 rows updated.\n")
        print_table(table_name, table)
        
    print(f"{55 * '#'}", end="")


def delete(words, database):
    table_name = words[1]
    condition = words[2].replace("WHERE", "").strip() if len(words) > 2 else ""
    conditions = clean_condition(condition) if condition else {}
    dict_conditions = "{" + ", ".join(f"'{k}': {v}" for k, v in conditions.items()) + "}" if conditions else "All rows"
    
    print(f"Deleted from '{table_name}' where {dict_conditions}")
    table = None
    
    try:
        table = database[table_name]
        length_table = len(table["rows"])  # Initial row length
        
        if condition:
            miss_columns = [col for col in conditions.keys() if col not in table["columns"]]  # Check for missing columns
            if miss_columns:
                raise ValueError(f"Column {', '.join(miss_columns)} does not exist")
            table["rows"] = [row for row in table["rows"] if not all(row.get(k) == v for k, v in conditions.items())]
        else:
            table["rows"] = []  # Delete all table if no condition
            
        deleted_count = length_table - len(table["rows"])
        print(f"{deleted_count} rows deleted.\n")
        if condition:
            print_table(table_name, table)
    except KeyError:
        print(f"Table {table_name} not found")
        print("0 rows deleted.")
    except ValueError as e:
        print(str(e))
        print("0 rows deleted.\n")
        print_table(table_name, table)
        
    print(f"{55 * '#'}", end="")


def join(words, database):
    """Function to join two tables based on a common column"""
    table1_name, table2_name = words[1].split(",")
    condition = words[2].replace("ON", "").strip()
    
    print(f"Join tables {table1_name} and {table2_name}")
    
    try:
        table1 = database[table1_name]
        table2 = database[table2_name]
        
        if condition not in table1["columns"] or condition not in table2["columns"]:
            raise ValueError(f"Column {condition} does not exist")
            
        joined_rows = []
        for row1 in table1["rows"]:
            for row2 in table2["rows"]:
                if row1[condition] == row2[condition]:  # Match rows based on the join condition
                    joined_row = {table1_name: {}, table2_name: {}}
                    for col in table1["columns"]:
                        joined_row[table1_name][col] = row1[col]
                    for col in table2["columns"]:
                        joined_row[table2_name][col] = row2[col]
                    joined_rows.append(joined_row)  # Add the matched rows
                    
        print(f"Join result ({len(joined_rows)} rows):\n")
        print_table("Joined Table", joined_rows)
    except KeyError:
        print(f"Table {table1_name if table1_name not in database else table2_name} does not exist")
    except ValueError as e:
        print(str(e))
        
    print(f"{55 * '#'}", end="")


def count(words, database):
    """Function to count rows in a table with an optional WHERE condition"""
    table_name = words[1]
    
    try:
        table = database[table_name]
        condition = words[2].replace("WHERE", "").strip()
        
        if condition == "*":
            counter = len(table["rows"])  # Count all rows
        else:
            conditions = clean_condition(condition)
            miss_columns = [col for col in conditions.keys() if col not in table["columns"]]  # Check for missing columns
            if miss_columns:
                raise ValueError(f"Column {', '.join(miss_columns)} does not exist")
            counter = len(match_rows(table, conditions))  # Count rows that match the condition
            
        print(f"Count: {counter}")
        print(f"Total number of entries in '{table_name}' is {counter}")
    except KeyError:
        print(f"Table {table_name} not found")
        print(f"Total number of entries in '{table_name}' is 0")
    except ValueError as e:
        print(str(e))
        print(f"Total number of entries in '{table_name}' is 0")
        
    print(f"{55 * '#'}", end="")


def print_table(table_name, table):
    try:
        columns = table["columns"]
        rows = table["rows"]
        
        # Calculate the width of each column
        col_widths = {col: max(len(col), max((len(str(row.get(col, ""))) for row in rows), default=0)) for col in columns}
        
        header = " | ".join(f"{col:<{col_widths[col]}}" for col in columns)
        separator = "-+-".join("-" * col_widths[col] for col in columns)
        
        print(f"Table: {table_name}")
        print(f"+-{separator}-+")
        print(f"| {header} |")
        print(f"+-{separator}-+")
        
        for row in rows:
            row_str = " | ".join(f"{str(row.get(col, '')):<{col_widths[col]}}" for col in columns)
            print(f"| {row_str} |")
        print(f"+-{separator}-+")
        
    except TypeError:
        """For Joined Table"""
        if not table:
            return
            
        table_names = list(table[0].keys())
        columns1 = list(table[0][table_names[0]].keys())
        columns2 = list(table[0][table_names[1]].keys())
        
        rows1, rows2 = [], []
        for row in table:
            rows1.append([str(val) for val in row[table_names[0]].values()])
            rows2.append([str(val) for val in row[table_names[1]].values()])
            
        col1_widths = {col: max(len(col), max((len(r[i]) for r in rows1), default=0)) for i, col in enumerate(columns1)}
        col2_widths = {col: max(len(col), max((len(r[i]) for r in rows2), default=0)) for i, col in enumerate(columns2)}
        
        header1 = " | ".join(f"{col:<{col1_widths[col]}}" for col in columns1)
        separator1 = "-+-".join("-" * col1_widths[col] for col in columns1)
        header2 = " | ".join(f"{col:<{col2_widths[col]}}" for col in columns2)
        separator2 = "-+-".join("-" * col2_widths[col] for col in columns2)
        
        print(f"Table: {table_name}")
        print(f"+-{separator1}-+-{separator2}-+")
        print(f"| {header1} | {header2} |")
        print(f"+-{separator1}-+-{separator2}-+")
        
        for r1, r2 in zip(rows1, rows2):
            row_str1 = " | ".join(f"{r1[i]:<{col1_widths[col]}}" for i, col in enumerate(columns1))
            row_str2 = " | ".join(f"{r2[i]:<{col2_widths[col]}}" for i, col in enumerate(columns2))
            print(f"| {row_str1} | {row_str2} |")
        print(f"+-{separator1}-+-{separator2}-+")


def clean_condition(condition):
    # Strips curly braces, and returns a dictionary
    conditions = condition.strip("{}").strip().split(",")
    result = {}
    for pair in conditions:
        if ":" not in pair:
            continue
        key, value = pair.split(":")
        key = key.strip().replace('"', '').replace("'", "")
        value = value.strip().replace('"', '').replace("'", "")
        if value.isdigit():
            value = str(value)
        result[key] = value
    return result


def match_rows(table, conditions):
    # All key-value pairs match
    return [row for row in table["rows"] if all(row.get(key) == value for key, value in conditions.items())]


def title(command, first_line, commands):
    if not first_line:
        if command == "CREATE_TABLE":
            print(f"\n\n{22 * '#'} CREATE {25 * '#'}")
        elif command == "JOIN":
            print(f"\n\n{23 * '#'} JOIN {26 * '#'}")
        elif command in commands:
            print(f"\n\n{22 * '#'} {command} {25 * '#'}")
    else:
        if command == "CREATE_TABLE":
            print(f"{22 * '#'} CREATE {25 * '#'}")
        elif command == "JOIN":
            print(f"{23 * '#'} JOIN {27 * '#'}")
        elif command in commands:
            print(f"{22 * '#'} {command} {25 * '#'}")


#------------------------Main Function-------------------#

def main():
    database = {}
    first_line = True
    commands = {
        "CREATE_TABLE": create_table, 
        "INSERT": insert, 
        "SELECT": select, 
        "UPDATE": update,
        "DELETE": delete, 
        "COUNT": count, 
        "JOIN": join
    }
    
    try:
        with open(argv[1], "r") as input_file:
            lines = input_file.readlines()
            
        for line in lines:
            line = line.strip()
            if not line:  # Skip empty lines
                continue
                
            words = line.split(" ", 2)
            command = words[0]
            
            title(command, first_line, commands)
            
            if command in commands:
                commands[command](words, database)
                first_line = False
            else:
                continue
                
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()