"""Convert V29 format to V102 format"""
import json
from jcns_shared import hash_string

def convert_v29_to_v102_constraint_format(v29_json_path, output_json_path):
    with open(v29_json_path, 'r') as f:
        v29_data = json.load(f)
    
    bone_data_list = v29_data["afterHeaders"]["boneData"]
    
    # Build new constraint data array
    driving_constraint_datas = []
    all_hash_pairs = set()
    driver_hash_to_targets = {}
    
    for bone_entry in bone_data_list:
        driven_joint_name = bone_entry["drivenKey"]["drivenJointName"]["value"]
        
        # Process each driver - each driver creates a separate constraint data entry
        for driver_header in bone_entry["driverJointHeaders"]:
            driver_bone_name = driver_header["driverBoneName"]["value"]
            data = driver_header["data"]
            
            # Create sourceJointSourcingData from driver joint
            source_sourcing_data = {
                "content": {
                    "f1": data.get("f7", 0.0),
                    "f2": data.get("f8", 0.0),
                    "f3": data.get("f9", 0.0),
                    "f4": data.get("f10", 1.0),
                    "inputCurrent": data.get("inputCurrent", 0.0),
                    "inputMax": data.get("inputMax", 0.0),
                    "inputMin": data.get("inputMin", 0.0),
                    "int2": 0,
                    "int4": 0,
                    "jointHashIndexLookup": 0,  # Will be set during packing
                    "jointNameOffset": 0,  # Will be set during packing
                    "outputCurrent": data.get("outputCurrent", 0.0),
                    "outputMax": data.get("outputMax", 0.0),
                    "outputMin": data.get("outputMin", 0.0),
                    "reserved_0x00": "b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00'",
                    "reserved_0x18": data.get('A', 3),
                    "reserved_0x19": data.get('B', 3),
                    "sourceAxis": data.get("sourceAxis", 0),
                    "reserved_0x1B": data.get('D', 1)
                },
                "jointName": driver_bone_name
            }
            
            # Hash the names
            driver_hash = hash_string(driver_bone_name)
            target_hash = hash_string(driven_joint_name)
            
            # Add hash pair
            hash_pair = (driver_hash, target_hash)
            all_hash_pairs.add(hash_pair)
            
            # Track targets for this driver
            if driver_hash not in driver_hash_to_targets:
                driver_hash_to_targets[driver_hash] = set()
            driver_hash_to_targets[driver_hash].add(target_hash)
            
            # Create a new constraint data entry for each driver (DO NOT MERGE)
            constraint_data = {
                "array1": [],
                "content": {
                    "applyAxis": bone_entry["drivenKey"].get("applyAxis", 0),
                    "applyDestination": bone_entry["drivenKey"].get("applyDestination", 1),
                    "count1": 0,
                    "jointHash": data.get("boneHash", 0),
                    "jointHashLookupIndex": 0,  # Will be set during packing
                    "jointNameOffset": 0,  # Will be set during packing
                    "offset_0x00": 0,
                    "offset_0x18": 0,
                    "reserved_0x28": 0,
                    "reserved_0x2E": 49,
                    "reserved_0x30": 0,
                    "reserved_0x31": 0,
                    "reserved_0x32": "b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00'",
                    "reserved_0x3C": 1.0,
                    "reserved_0x40": "b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00'",
                    "reserved_0x4A": 0,
                    "reserved_0x4B": 1,
                    "reserved_0x4C": 0,
                    "reserved_0x4D": 1,
                    "reserved_0x4E": 0,
                    "reserved_0x4F": 0,
                    "sourceJointCount": 1,  # Always 1 since we're not merging
                    "sourceJointSourcingDatasOffset": 0  # Will be set during packing
                },
                "targetJointName": driven_joint_name,
                "sourceJointSourcingDatas": [source_sourcing_data]
            }
            driving_constraint_datas.append(constraint_data)
    
    # Build hash infos
    driving_constraint_hash_infos = []
    for driver_hash in sorted(driver_hash_to_targets.keys()):
        target_hashes = sorted(list(driver_hash_to_targets[driver_hash]))
        hash_info = {
            "content": {
                "sourceHashCount": len(target_hashes),
                "offset": 0  # Will be set during packing
            },
            "targetJointHash": driver_hash,
            "sourceHashes": target_hashes
        }
        driving_constraint_hash_infos.append(hash_info)
    
    # Build hash pairs (targetHash first, sourceHash second)
    hash_pairs = []
    for source_hash, target_hash in sorted(all_hash_pairs):
        hash_pairs.append({
            "targetHash": target_hash,
            "sourceHash": source_hash
        })
    
    # Create new constraint data structure
    new_constraint_data = {
        "array1": [],
        "array3": [{"unk0": "b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00'"}],
        "array8": [],
        "constraint_type": 15,
        "content": {
            "array1_0x00": 0,
            "drivingConstraintDatasOffset": 0,
            "array3_0x10": 0,
            "array4_0x18": 0,
            "array5_0x20": 0,
            "array6_0x28": 0,
            "array7_0x30": 0,
            "array8_0x38": 0,
            "array9_0x40": 0,
            "array10_0x48": 0,
            "array11_0x50": 0,
            "array12_0x58": 0,
            "array13_0x60": 0,
            "drivingConstraintHashInfosOffset": 0,
            "hashLookupTableOffset": 0,
            "var16_0x78": 0,
            "hashLookupTableCount": 0,  # Will be set during packing
            "reserved_0x82": "b'\\x00\\x00'",
            "unkArray1Count": 0,
            "drivingConstraintDataCount": len(driving_constraint_datas),
            "drivingConstraintHashInfoCount": len(driving_constraint_hash_infos),
            "unkArray3Count": 1,  # 1 dummy array3 entry
            "unkUnkCount": 0,
            "unkUnkCount2": 0,
            "unkArray8Count": 0,
            "isVar16OffsetOrNot": 0,
            "reserved_0x93": 0,
            "reserved_0x94": 0,
            "unkArray10Count": 0,
            "reserved_0x98": "b'\\x00\\x00'",
            "unkArray13Count": 1,  # 1 dummy array13 entry
            "unk_0x9C": 0,
            "unk_0x9D": 1,  # Copied from reference file
            "reserved_0xA0": 0,
            "sourcingDataArrayOffset": 0
        },
        "drivingConstraintDatas": driving_constraint_datas,
        "drivingConstraintHashInfos": driving_constraint_hash_infos,
        "hashPairs": hash_pairs
    }
    
    # Create output JSON with new constraint data
    output_data = {
        "constraintData": [new_constraint_data],
        "constraintDataPointerArray": [80],
        "constraintTypeArray": [15],
        "header": {
            "constraintDataPointerArrayOffset": 64,
            "constraintTypeArrayOffset": 48,
            "id": "b'jcns'",
            "jcnsVer": 102,
            "reserved_0x08": "b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00'",
            "reserved_0x18": "b'\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00'",
            "totalConstraintData": 1
        }
    }
    
    # Write output
    with open(output_json_path, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"Converted {len(bone_data_list)} bone entries")
    print(f"Created {len(driving_constraint_datas)} constraint datas")
    print(f"Created {len(driving_constraint_hash_infos)} hash infos")
    print(f"Created {len(hash_pairs)} hash pairs")
    print(f"Output written to {output_json_path}")

if __name__ == "__main__":
    convert_v29_to_v102_constraint_format(
        "test/Jcns_Asura_Learn.json",
        "test/Jcns_Asura_Learn_102.json"
    )
