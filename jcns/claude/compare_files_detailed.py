"""
Detailed comparison of original vs repacked JCNS files, excluding hash-related differences.
"""
import json
import sys

def load_json(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def compare_values(original, repacked, path=""):
    """Recursively compare two structures, excluding hash indices and hash table"""
    differences = []
    
    # Skip hash-related fields
    skip_fields = {
        'jointHashLookupIndex',
        'jointHashIndexLookup', 
        'hashLookupTable',
        'drivingConstraintHashInfos',
        'targetJointHash',
        'sourceHashes',
        'offset',  # offsets in hash info might differ
    }
    
    if type(original) != type(repacked):
        differences.append((path, f"Type mismatch: {type(original).__name__} vs {type(repacked).__name__}"))
        return differences
    
    if isinstance(original, dict):
        all_keys = set(original.keys()) | set(repacked.keys())
        for key in all_keys:
            if key in skip_fields:
                continue
            
            new_path = f"{path}.{key}" if path else key
            
            if key not in original:
                differences.append((new_path, f"Missing in original: {repacked[key]}"))
            elif key not in repacked:
                differences.append((new_path, f"Missing in repacked: {original[key]}"))
            else:
                differences.extend(compare_values(original[key], repacked[key], new_path))
    
    elif isinstance(original, list):
        if len(original) != len(repacked):
            differences.append((path, f"List length mismatch: {len(original)} vs {len(repacked)}"))
        else:
            for i, (orig_item, repack_item) in enumerate(zip(original, repacked)):
                differences.extend(compare_values(orig_item, repack_item, f"{path}[{i}]"))
    
    else:
        if original != repacked:
            differences.append((path, f"Value: {original} → {repacked}"))
    
    return differences

def main():
    original = load_json('test/Jcns_102_ReyDau_Waist.json')
    repacked = load_json('test/Jcns_102_ReyDau_Waist_Repack.json')
    
    differences = compare_values(original, repacked)
    
    if not differences:
        print("✓ No differences found (excluding hash-related fields)")
        return
    
    print(f"Found {len(differences)} differences:\n")
    
    # Group by field type
    offset_diffs = []
    other_diffs = []
    
    for path, diff in differences:
        if 'offset' in path.lower() or 'Offset' in path:
            offset_diffs.append((path, diff))
        else:
            other_diffs.append((path, diff))
    
    if other_diffs:
        print("=== NON-OFFSET DIFFERENCES ===")
        for path, diff in other_diffs:
            print(f"{path}: {diff}")
        print()
    
    if offset_diffs:
        print("=== OFFSET DIFFERENCES ===")
        for path, diff in offset_diffs:
            print(f"{path}: {diff}")

if __name__ == '__main__':
    main()
