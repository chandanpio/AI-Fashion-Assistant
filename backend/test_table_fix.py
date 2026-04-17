"""
Test script for inline table fixing function.
"""
import re


def _fix_inline_tables(text: str) -> str:
    """
    Fix tables that are generated on a single line.
    
    SURGICAL FIX: Only targets inline table patterns, doesn't touch other content.
    
    Example input:  "Intro. | Col1 | Col2 | |---|---| | Data1 | Data2 | | Data3 | Data4 |"
    Example output: "Intro.\n\n| Col1 | Col2 |\n|---|---|\n| Data1 | Data2 |\n| Data3 | Data4 |"
    """
    lines = text.split('\n')
    result = []
    
    for line in lines:
        stripped = line.strip()
        
        # Quick check: does this look like an inline table?
        # Must have: (1) Multiple pipes, (2) Separator pattern |---|
        if '|' in stripped and '|---' in stripped:
            pipe_count = stripped.count('|')
            
            # If 9+ pipes, it's likely an inline table (3+ rows)
            # Normal single table row with 3 columns = 4 pipes
            if pipe_count >= 9:
                # Extract intro text if present (ends with . ! or ?)
                intro_match = re.match(r'^([^|]+[.!?])\s+(\|.*)$', stripped)
                intro_text = ""
                table_text = stripped
                
                if intro_match:
                    intro_text = intro_match.group(1).strip()
                    table_text = intro_match.group(2).strip()
                
                # Add intro with blank line
                if intro_text:
                    result.append(intro_text)
                    result.append('')  # Blank line
                
                # Parse table: Split by | to get cells
                cells = [c.strip() for c in table_text.split('|') if c.strip()]
                
                # Find separator markers (cells that are only dashes)
                # First separator position tells us column count
                num_cols = None
                for i, cell in enumerate(cells):
                    if re.match(r'^-+$', cell.strip()):
                        num_cols = i
                        break
                
                if num_cols and num_cols > 0:
                    # Build rows
                    table_rows = []
                    i = 0
                    while i < len(cells):
                        # Check if next num_cols cells are all separators
                        is_separator_row = all(
                            re.match(r'^-+$', cells[j].strip()) 
                            for j in range(i, min(i + num_cols, len(cells)))
                        )
                        
                        if is_separator_row:
                            # This is a separator row
                            table_rows.append('|' + '|'.join(['---' for _ in range(num_cols)]) + '|')
                            i += num_cols
                        else:
                            # Regular data row
                            row_cells = cells[i:i+num_cols]
                            if len(row_cells) == num_cols:  # Only add complete rows
                                table_rows.append('| ' + ' | '.join(row_cells) + ' |')
                            i += num_cols
                    
                    # Add all table rows
                    result.extend(table_rows)
                else:
                    # Couldn't determine column count - keep original
                    result.append(line)
            else:
                # Not an inline table, keep original
                result.append(line)
        else:
            # No table pattern, keep original
            result.append(line)
    
    return '\n'.join(result)


# Test with the actual output from the user
test_input = "Python favors readability, strong data/ML libraries and synchronous scripting, while JavaScript dominates web runtimes, event-driven async I/O and full‑stack web development. | Feature | Python | JavaScript | |---|---|---| | Syntax & learning curve | Clear, indentation-based, beginner-friendly | C-like syntax, flexible but has historical quirks | | Performance | Generally slower for raw CPU work on CPython; optimized C extensions and PyPy available | Fast JIT engines (V8) give strong raw and I/O performance in many workloads |"

print("===== INPUT =====")
print(test_input)
print("\n===== OUTPUT =====")
output = _fix_inline_tables(test_input)
print(output)
print("\n===== OUTPUT (repr) =====")
print(repr(output))
