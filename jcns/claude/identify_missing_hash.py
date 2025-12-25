"""
Identify which joint hash is missing from the repacked hash lookup table.
Compares original and repacked JCNS files to find missing hashes.
"""

import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from jcns_shared import hash_string


def extract_all_joint_names(jcns_dict):
    """
    Extract all unique joint names from a JCNS data structure.
    
    Args:
        jcns_dict: Parsed JCNS JSON dictionary
        
    Returns:
        Set of unique joint names
    """
    joint_names = set()
    
    # Get target joint names from driving constraint datas
    for constraint_data in jcns_dict.get("constraintData", []):
        for driving_data in constraint_data.get("drivingConstraintDatas", []):
            if "targetJointName" in driving_data:
                joint_names.add(driving_data["targetJointName"])
        
        # Get source joint names
        for driving_data in constraint_data.get("drivingConstraintDatas", []):
            for source_data in driving_data.get("sourceJointSourcingDatas", []):
                if "jointName" in source_data:
                    joint_names.add(source_data["jointName"])
    
    return joint_names


def main():
    # Load original and repacked files
    original_file = Path(__file__).parent.parent / "test" / "Jcns_102_ReyDau_Waist.json"
    repacked_file = Path(__file__).parent.parent / "test" / "Jcns_102_ReyDau_Waist_Repack.json"
    
    if not original_file.exists():
        print(f"Error: Original file not found: {original_file}")
        return
    
    if not repacked_file.exists():
        print(f"Error: Repacked file not found: {repacked_file}")
        return
    
    with open(original_file, 'r') as f:
        original = json.load(f)
    
    with open(repacked_file, 'r') as f:
        repacked = json.load(f)
    
    # Get hash lookup tables
    original_hashes = set(original["constraintData"][0]["hashLookupTable"])
    repacked_hashes = set(repacked["constraintData"][0]["hashLookupTable"])
    
    print("=" * 70)
    print("JCNS Hash Lookup Table Comparison")
    print("=" * 70)
    
    print(f"\nOriginal hash count: {len(original_hashes)}")
    print(f"Repacked hash count: {len(repacked_hashes)}")
    
    # Find missing hashes
    missing_hashes = original_hashes - repacked_hashes
    
    if not missing_hashes:
        print("\n✓ No missing hashes - hash lookup tables match!")
        return
    
    print(f"\n✗ Missing hashes in repacked file: {len(missing_hashes)}")
    print("-" * 70)
    
    # Extract all joint names from original file
    joint_names = extract_all_joint_names(original)
    
    # Create mapping of hash to joint names
    hash_to_joints = {}
    for joint_name in joint_names:
        joint_hash = hash_string(joint_name)
        if joint_hash not in hash_to_joints:
            hash_to_joints[joint_hash] = []
        hash_to_joints[joint_hash].append(joint_name)
    
    # Report missing hashes with joint names
    print("\nMissing hashes and their joint names:")
    print()
    for missing_hash in sorted(missing_hashes):
        if missing_hash in hash_to_joints:
            joint_names_str = ", ".join(hash_to_joints[missing_hash])
            print(f"  Hash: {missing_hash:10d} (0x{missing_hash:08X})")
            print(f"  Joint: {joint_names_str}")
            print()
        else:
            print(f"  Hash: {missing_hash:10d} (0x{missing_hash:08X})")
            print(f"  Joint: [Unknown joint name]")
            print()
    
    # Additional analysis: check if missing hashes are source or target joints
    print("-" * 70)
    print("Analysis: Hash Classification")
    print()
    
    for missing_hash in sorted(missing_hashes):
        if missing_hash in hash_to_joints:
            joint_name = hash_to_joints[missing_hash][0]
            is_source = False
            is_target = False
            
            for constraint_data in original["constraintData"]:
                for driving_data in constraint_data["drivingConstraintDatas"]:
                    if driving_data.get("targetJointName") == joint_name:
                        is_target = True
                    for source_data in driving_data.get("sourceJointSourcingDatas", []):
                        if source_data.get("jointName") == joint_name:
                            is_source = True
            
            classification = []
            if is_source:
                classification.append("SOURCE JOINT")
            if is_target:
                classification.append("TARGET JOINT")
            
            print(f"  {joint_name:20s} -> {', '.join(classification)}")


if __name__ == "__main__":
    main()
