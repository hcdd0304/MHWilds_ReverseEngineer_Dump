"""
Verify that hash lookup tables are complete and indices point correctly.
Checks if jointHashIndexLookup and jointHashLookupIndex properly index the hash lookup table.
"""

import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from jcns_shared import hash_string


def verify_hash_lookup_indices(jcns_dict, file_name):
    """
    Verify that all hash indices in the constraint data point to valid hashes in the lookup table.
    
    Args:
        jcns_dict: Parsed JCNS JSON dictionary
        file_name: Name of file being checked (for reporting)
        
    Returns:
        Tuple of (all_valid: bool, errors: list)
    """
    hash_lookup_table = jcns_dict['constraintData'][0]['hashLookupTable']
    errors = []
    
    print(f"\n{'='*120}")
    print(f"VERIFICATION: {file_name}")
    print(f"{'='*120}")
    print(f"\nHash Lookup Table has {len(hash_lookup_table)} entries\n")
    
    # Check drivingConstraintDatas
    for constraint_idx, constraint in enumerate(jcns_dict['constraintData'][0]['drivingConstraintDatas']):
        content = constraint['content']
        target_joint_name = constraint.get('targetJointName', '')
        target_joint_hash = content.get('jointHash', 0)
        target_index = content.get('jointHashLookupIndex', -1)
        
        # Verify target joint hash index
        if target_index >= 0:
            if target_index >= len(hash_lookup_table):
                errors.append({
                    'type': 'TARGET_INDEX_OUT_OF_RANGE',
                    'constraint': constraint_idx,
                    'joint': target_joint_name,
                    'index': target_index,
                    'table_size': len(hash_lookup_table),
                    'hash': target_joint_hash
                })
            else:
                looked_up_hash = hash_lookup_table[target_index]
                if looked_up_hash != target_joint_hash:
                    errors.append({
                        'type': 'TARGET_HASH_MISMATCH',
                        'constraint': constraint_idx,
                        'joint': target_joint_name,
                        'index': target_index,
                        'expected_hash': target_joint_hash,
                        'actual_hash': looked_up_hash
                    })
        
        # Check source joints
        for source_idx, source_data in enumerate(constraint.get('sourceJointSourcingDatas', [])):
            source_content = source_data.get('content', {})
            source_joint_name = source_data.get('jointName', '')
            source_joint_hash = hash_string(source_joint_name)
            source_index = source_content.get('jointHashIndexLookup', -1)
            
            # Verify source joint hash index
            if source_index >= 0:
                if source_index >= len(hash_lookup_table):
                    errors.append({
                        'type': 'SOURCE_INDEX_OUT_OF_RANGE',
                        'constraint': constraint_idx,
                        'source': source_idx,
                        'joint': source_joint_name,
                        'index': source_index,
                        'table_size': len(hash_lookup_table),
                        'hash': source_joint_hash
                    })
                else:
                    looked_up_hash = hash_lookup_table[source_index]
                    if looked_up_hash != source_joint_hash:
                        errors.append({
                            'type': 'SOURCE_HASH_MISMATCH',
                            'constraint': constraint_idx,
                            'source': source_idx,
                            'joint': source_joint_name,
                            'index': source_index,
                            'expected_hash': source_joint_hash,
                            'actual_hash': looked_up_hash
                        })
    
    return len(errors) == 0, errors


def check_all_hashes_in_table(jcns_dict):
    """
    Check if all joint hashes used in constraints are present in the hash lookup table.
    
    Args:
        jcns_dict: Parsed JCNS JSON dictionary
        
    Returns:
        Tuple of (all_present: bool, missing_hashes: dict)
    """
    hash_lookup_table = set(jcns_dict['constraintData'][0]['hashLookupTable'])
    used_hashes = {}
    missing = {}
    
    # Collect all used hashes
    for constraint in jcns_dict['constraintData'][0]['drivingConstraintDatas']:
        # Target joint
        target_joint_name = constraint.get('targetJointName', '')
        if target_joint_name:
            target_hash = hash_string(target_joint_name)
            if target_joint_name not in used_hashes:
                used_hashes[target_joint_name] = target_hash
        
        # Source joints
        for source_data in constraint.get('sourceJointSourcingDatas', []):
            source_joint_name = source_data.get('jointName', '')
            if source_joint_name:
                source_hash = hash_string(source_joint_name)
                if source_joint_name not in used_hashes:
                    used_hashes[source_joint_name] = source_hash
    
    # Check which hashes are missing
    for joint_name, joint_hash in used_hashes.items():
        if joint_hash not in hash_lookup_table:
            missing[joint_name] = joint_hash
    
    return len(missing) == 0, used_hashes, missing


def main():
    # Load files
    original_file = Path(__file__).parent.parent / "test" / "Jcns_102_ReyDau_Waist.json"
    repacked_file = Path(__file__).parent.parent / "test" / "Jcns_102_ReyDau_Waist_Repack.json"
    
    if not original_file.exists() or not repacked_file.exists():
        print("Error: Required JSON files not found")
        return
    
    with open(original_file, 'r') as f:
        original = json.load(f)
    
    with open(repacked_file, 'r') as f:
        repacked = json.load(f)
    
    print("\n" + "="*120)
    print("JCNS HASH LOOKUP TABLE VERIFICATION")
    print("="*120)
    
    # Check 1: Are all hashes present in lookup tables?
    print("\n" + "="*120)
    print("CHECK 1: Are all used hashes present in the lookup table?")
    print("="*120)
    
    orig_complete, orig_used, orig_missing = check_all_hashes_in_table(original)
    repack_complete, repack_used, repack_missing = check_all_hashes_in_table(repacked)
    
    print(f"\nORIGINAL FILE:")
    print(f"  Used joints: {len(orig_used)}")
    print(f"  Lookup table size: {len(original['constraintData'][0]['hashLookupTable'])}")
    if orig_missing:
        print(f"  ✗ MISSING HASHES: {len(orig_missing)}")
        for joint, hash_val in orig_missing.items():
            print(f"    - {joint}: {hash_val}")
    else:
        print(f"  ✓ All hashes present")
    
    print(f"\nREPACKED FILE:")
    print(f"  Used joints: {len(repack_used)}")
    print(f"  Lookup table size: {len(repacked['constraintData'][0]['hashLookupTable'])}")
    if repack_missing:
        print(f"  ✗ MISSING HASHES: {len(repack_missing)}")
        for joint, hash_val in repack_missing.items():
            print(f"    - {joint}: {hash_val}")
    else:
        print(f"  ✓ All hashes present")
    
    # Check 2: Do indices point to correct hashes?
    print("\n" + "="*120)
    print("CHECK 2: Do jointHashLookupIndex and jointHashIndexLookup point correctly?")
    print("="*120)
    
    orig_valid, orig_errors = verify_hash_lookup_indices(original, "ORIGINAL FILE")
    if orig_valid:
        print("\n✓ All indices point to correct hashes")
    else:
        print(f"\n✗ Found {len(orig_errors)} index errors:")
        for error in orig_errors[:10]:  # Show first 10
            if error['type'] == 'TARGET_INDEX_OUT_OF_RANGE':
                print(f"  [{error['constraint']}] Target '{error['joint']}': index {error['index']} >= table size {error['table_size']}")
            elif error['type'] == 'TARGET_HASH_MISMATCH':
                print(f"  [{error['constraint']}] Target '{error['joint']}': index {error['index']} -> hash {error['actual_hash']} (expected {error['expected_hash']})")
            elif error['type'] == 'SOURCE_INDEX_OUT_OF_RANGE':
                print(f"  [{error['constraint']}.{error['source']}] Source '{error['joint']}': index {error['index']} >= table size {error['table_size']}")
            elif error['type'] == 'SOURCE_HASH_MISMATCH':
                print(f"  [{error['constraint']}.{error['source']}] Source '{error['joint']}': index {error['index']} -> hash {error['actual_hash']} (expected {error['expected_hash']})")
    
    repack_valid, repack_errors = verify_hash_lookup_indices(repacked, "REPACKED FILE")
    if repack_valid:
        print("\n✓ All indices point to correct hashes")
    else:
        print(f"\n✗ Found {len(repack_errors)} index errors:")
        for error in repack_errors[:10]:  # Show first 10
            if error['type'] == 'TARGET_INDEX_OUT_OF_RANGE':
                print(f"  [{error['constraint']}] Target '{error['joint']}': index {error['index']} >= table size {error['table_size']}")
            elif error['type'] == 'TARGET_HASH_MISMATCH':
                print(f"  [{error['constraint']}] Target '{error['joint']}': index {error['index']} -> hash {error['actual_hash']} (expected {error['expected_hash']})")
            elif error['type'] == 'SOURCE_INDEX_OUT_OF_RANGE':
                print(f"  [{error['constraint']}.{error['source']}] Source '{error['joint']}': index {error['index']} >= table size {error['table_size']}")
            elif error['type'] == 'SOURCE_HASH_MISMATCH':
                print(f"  [{error['constraint']}.{error['source']}] Source '{error['joint']}': index {error['index']} -> hash {error['actual_hash']} (expected {error['expected_hash']})")
    
    # Summary
    print("\n" + "="*120)
    print("SUMMARY")
    print("="*120)
    
    print(f"\nORIGINAL FILE: ", end="")
    if orig_complete and orig_valid:
        print("✓ PASS (all hashes present and indices correct)")
    else:
        if not orig_complete:
            print(f"✗ FAIL (missing hashes)", end="")
        if not orig_valid:
            print(f"✗ FAIL (incorrect indices)", end="")
        print()
    
    print(f"REPACKED FILE: ", end="")
    if repack_complete and repack_valid:
        print("✓ PASS (all hashes present and indices correct)")
    else:
        if not repack_complete:
            print(f"✗ FAIL (missing hashes)", end="")
        if not repack_valid:
            print(f"✗ FAIL (incorrect indices)", end="")
        print()


if __name__ == "__main__":
    main()
