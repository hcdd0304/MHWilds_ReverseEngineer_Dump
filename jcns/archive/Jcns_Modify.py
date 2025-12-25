import argparse
from email.policy import default
import json
import ast
import io
import pprint
from construct import (
    Struct,
    Int32ul,
    Int16ul,
    Int64ul,
    Bytes,
    IfThenElse,
    Switch,
    this,
    Pointer,
    CString,
    Array,
    Int8ul,
    Float32l,
    If,
    Container,
    Pass
)

import mmh3

def CStringUtf16():
    return CString("utf-16-le")

JCNSStringType1 = Struct(
    "offset" / Int64ul,
    "value" / IfThenElse(this.offset > 0, Pointer(this.offset, CStringUtf16()), Pass),
)

JCNSStringType2 = Struct(
    "zero" / Int64ul,
    "offset" / Int64ul,
    "value" / IfThenElse(this.offset > 0, Pointer(this.offset, CStringUtf16()), Pass),
)

# Define your JCNS structures here (simplified example)
JCNSHeader = Struct(
    "jcnsVer" / Int32ul,
    "id" / Bytes(4),
    "ukn1" / Bytes(72),
    "boneHdrOff" / Int64ul,
    "afterOffset" / Int64ul,
    "fileSize" / Int64ul,
    "ukn2" / Switch(this.jcnsVer, {
        12: Bytes(32),
        11: Bytes(24),
        22: Bytes(58),
        29: Bytes(56),
    }, default=Bytes(0)),
    # Haven't seen it used yet
    "offset1" / IfThenElse(this.jcnsVer == 29, Int64ul, Pass),
    "constraintOptionTableOffset" / IfThenElse(this.jcnsVer == 29, Int64ul, Pass),
    "boneCount" / Int16ul,
    "afterCount" / Int16ul,
    "constraintOptionCount" / IfThenElse(this.jcnsVer == 29, Int16ul, Pass),
    "ukn3" / Switch(this.jcnsVer, {
        12: Bytes(20),
        11: Bytes(12),
        29: Bytes(26),
    }, default=Bytes(0)),
)

JCNSBoneHdrEntry = Struct(
    "boneName1Ptr" / Int64ul,
    "boneName2Ptr" / Int64ul,
    "boneName3Ptr" / Int64ul,
    "ukn" / Bytes(40),
)

JCNSBoneHeader = Struct(
    "boneHdrs" / Array(this._.header.boneCount, JCNSBoneHdrEntry),
)

JCNSDriverJointData = Struct(
    "boneHash" / Int32ul,
    "skip4" / Bytes(4),
    # Where the hell it tells people that we get value from rotation?
    "A" / Int8ul,               # Not sure, changing does not change anything really
    "B" / Int8ul,               # Better to be 3 all the time
    "sourceAxis" / Int8ul,
    "D" / Int8ul,               # Better to be 1 all the time?
    "unknint" / Int32ul,
    "inputMin" / Float32l,
    "inputCurrent" / Float32l,
    "inputMax" / Float32l,
    "outputMin" / Float32l,
    "outputCurrent" / Float32l,
    "outputMax" / Float32l,
    "f7" / Float32l,
    "f8" / Float32l,
    "f9" / Float32l,
    "f10" / Float32l,
)

JCNSDriverJoint = Struct(
    "driverBoneName" / JCNSStringType2,
    "data" / JCNSDriverJointData,
)

# 0.11 0.06 -0.00 hand
BeforeBoneHdr = Struct(
    "ukn" / Bytes(12)
)

JCNSDrivenKey = Struct(
    "beforeBoneHdrOff" / Int64ul,
    "driverJointOff" / Int64ul,
    "drivenJointName" / JCNSStringType1,
    "unkn64" / IfThenElse(this._._._.header.jcnsVer == 29, Int64ul, Pass),
    "hash" / Int32ul,
    "ukn" / Int32ul,
    "beforeHdrCount" / Int8ul,
    "driverJointCount" / Int8ul,
    # Byte 0: Always need to be one or game crashes
    # Byte 1: 
    # Byte 3: axis apply (0 = X, 1 = Y, 2 = Z, never seen 3)
    "unk1" / Int8ul,
    "applyDestination" / Int8ul, # 0x00: driven key translation, 0x01: driven key rotation, 0x02: driven key scale
    "unk2" / Int8ul,  # Always 0x00
    "applyAxis" / Int8ul,  # 0x00: X, 0x01: Y, 0x02: Z
    "ukn3" / Bytes(14),
    "ukn_float" / Float32l,
    "ukn4" / Bytes(16),
)

JCNSBoneData = Struct(
    "drivenKey" / JCNSDrivenKey,
    "beforeBoneHdrs" / IfThenElse(this.drivenKey.beforeBoneHdrOff > 0,
        Pointer(this.drivenKey.beforeBoneHdrOff,
            Array(this.drivenKey.beforeHdrCount, BeforeBoneHdr)
        )
    , Pass),
    "driverJointHeaders" / IfThenElse(this.drivenKey.driverJointOff > 0,
        Pointer(this.drivenKey.driverJointOff,
            Array(this.drivenKey.driverJointCount, JCNSDriverJoint)
        )
    , Pass),
)

JCNSAfterHeaders = Struct(
    "boneData" / Array(this._.header.afterCount, JCNSBoneData)
)

JCNSConstraintHashPair = Struct(
    "sourceJointHash" / Int32ul,
    "targetJointHash" / Int32ul,
)

JCNSConstraintOptionEntry = Struct(
    "offset" / Int64ul,
    "hashPairs"/ Pointer(this.offset, JCNSConstraintHashPair),
    "enable"/ Int64ul       # Extremely wild guess, always seems to be uint64 0x1
)

JCNSConstraintOptionTable = Struct(
    "options" / Array(this._.header.constraintOptionCount, JCNSConstraintOptionEntry),
)

JCNSFile = Struct(
    "header" / JCNSHeader,
    "boneHeader" / Pointer(this.header.boneHdrOff, JCNSBoneHeader),
    "afterHeaders" / Pointer(this.header.afterOffset, JCNSAfterHeaders),
    "constraintOptionTable" / IfThenElse(this.header.jcnsVer == 29,
        Pointer(this.header.constraintOptionTableOffset, JCNSConstraintOptionTable),
        Pass
    )
)

# 000000014ADA7F20
JCNSConstraintDataTypeA = Struct(
    "offset_0x00" / Int64ul,
)

JCNSConstraintDataTypeB = Struct(
    "offset_0x00" / Int64ul,
)

JCNSConstraintDataTypeC = Struct(
    "offset_0x00" / Int64ul,
    "offset_0x08" / Int64ul,
    "offset_0x10" / Int64ul,
)

JCNSConstraintDataTypeD = Struct(
    "offset_0x00" / Int64ul,
)

JCNSConstraintDataTypeF_Array1_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array2_1_Entry = Struct(
    "unk0" / Bytes(24),
)

# How the joint will source the data from the driver joint
JCNSConstraintDataTypeF_TargetJointSourcingData = Struct(
    "reserved_0x00" / Bytes(8),
    "jointNameOffset" / Int64ul,
    "int1" / Int32ul,
    "int2" / Int32ul,
    "reserved_0x18" / Int8ul,
    "sourceAxis" / Int8ul,
    "reserved_0x1A" / Int8ul,
    "reserved_0x1B" / Int8ul,
    "int4" / Int32ul,
    "inputMin" / Float32l,
    "inputCurrent" / Float32l,
    "inputMax" / Float32l,
    "outputMin" / Float32l,
    "outputCurrent" / Float32l,
    "outputMax" / Float32l,
    "f1" / Float32l,
    "f2" / Float32l,
    "f3" / Float32l,
    "f4" / Float32l,
    "jointName" / Pointer(this.jointNameOffset, CStringUtf16()),
)

JCNSConstraintDataTypeF_DrivingConstraintData = Struct(
    "offset_0x00" / Int64ul,                # Array of struct 24 bytes
    "targetJointSourcingDatasOffset" / Int64ul,                # Array of struct 72 bytes variable
    "jointNameOffset" / Int64ul,
    "offset_0x18" / Int64ul,
    "reserved_0x20" / Int32ul,
    "jointHash" / Int32ul,
    "reserved_0x28" / Int32ul,
    "count1" / Int8ul,
    "targetJointCount" / Int8ul,
    "reserved_0x2E" / Int32ul,
    "reserved_0x32" / Bytes(10),
    "reserved_0x3C"/ Float32l,
    "reserved_0x40" / Bytes(9),
    "applyDestination" / Int8ul,  # 0x00: driven key translation, 0x01: driven key rotation, 0x02: driven key scale
    "reserved_0x4A" / Int8ul,
    "reserved_0x4B" / Int8ul,
    "reserved_0x4C" / Int8ul,
    "applyAxis" / Int8ul,  # 0x00: X, 0x01: Y, 0x02: Z
    "reserved_0x4E" / Int8ul,
    "reserved_0x4F" / Int8ul,
    "array1" / Pointer(this.offset_0x00, Array(this.count1, JCNSConstraintDataTypeF_Array2_1_Entry)),
    "targetJointSourcingDatas" / Pointer(this.targetJointSourcingDatasOffset, Array(this.targetJointCount, JCNSConstraintDataTypeF_TargetJointSourcingData)),
    "sourceJointName" / Pointer(this.jointNameOffset, CStringUtf16())
)

JCNSConstraintDataTypeF_Array12_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array3_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array8_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array10_Entry = Struct(
    "unk0" / Bytes(80),
)

JCNSConstraintDataTypeF_ConstraintHashInfo = Struct(
    "offset" / Int64ul,
    "drivingJointCount" / Int64ul,
    "sourceJointHash" / Pointer(this.offset, Int32ul),
    "targetJointHashes" / Pointer(this.offset + 4, Array(this.drivingJointCount, Int32ul)),
)

JCNSConstraintDataTypeF_HashPairDump = Struct(
    "joint1Hash" / Int32ul,
    "joint2Hash" / Int32ul,
)

# ????? Probably some important stuffs, for real
JCNSConstraintDataTypeF = Struct(
    "array1_0x00" / Int64ul,        # Struct of 16 bytes variable 0x0
    "drivingConstraintDatasOffset" / Int64ul,    # Struct of 80 bytes variable  0x8
    "array3_0x10" / Int64ul,    # Struct of 16 bytes variable  0x10
    "array4_0x18" / Int64ul,    # 0x18
    "array5_0x20" / Int64ul,    # 0x20
    "array6_0x28" / Int64ul,    # 0x28
    "array7_0x30" / Int64ul,     # 0x30
    "array8_0x38" / Int64ul,     # 0x38       # Struct of 16 bytes variable . used in Rey Dau constraint. Who are you
    "array9_0x40" / Int64ul,    # 0x40
    "array10_0x48" / Int64ul,   # 0x48         # Struct of 80 bytes variable
    "array11_0x50" / Int64ul,   # 0x50
    "array12_0x58" / Int64ul,   # 0x58
    "array13_0x60" / Int64ul,   # 0x60
    "drivingConstraintHashInfosOffset" / Int64ul,      # 0x68         # Struct of 16 bytes variable
    "hashPairDumpOffset" / Int64ul,     # 0x70
    "var16_0x78" / Int64ul,     # 0x78
    "reserved_0x80"/ Bytes(4),                # 0x80
    "array1Count" / Int16ul,          # 0x84 - struct size: 16 bytes
    "drivingConstraintDataCount" / Int16ul,          # 0x86 - struct size: 80 bytes
    "drivingConstraintHashInfoCount" / Int16ul,         # 0x88 - struct size 16 bytes
    "array3Count" / Int16ul,         # 0x8A - struct size: 16 bytes
    "reserved_0x8C" / Bytes(4),                     # 0x8C
    "array8Count" / Int16ul,          # 0x90 - struct size: 16 bytes
    "isVar16OffsetOrNot" / Int8ul,        # 0x92
    "reserved_0x93" / Int8ul,                     # 0x93
    "reserved_0x94" / Int16ul,                  # 0x94
    "reserved_0x96" / Bytes(8),                    # 0x96
    "array10Count" / Int16ul,         # 0xA0 - struct size: 80 bytes
    # This seems like a simple weight constraint? Copy exactly something but with weight/scale? I dont know :(
    "array1" / Pointer(this.array1_0x00, Array(this.array1Count, JCNSConstraintDataTypeF_Array1_Entry)),
    "drivingConstraintDatas" / Pointer(this.drivingConstraintDatasOffset, Array(this.drivingConstraintDataCount, JCNSConstraintDataTypeF_DrivingConstraintData)),
    "array8" / Pointer(this.array8_0x38, Array(this.array8Count, JCNSConstraintDataTypeF_Array8_Entry)),
    "drivingConstraintHashInfos" / Pointer(this.drivingConstraintHashInfosOffset, Array(this.drivingConstraintHashInfoCount, JCNSConstraintDataTypeF_ConstraintHashInfo)),
    # At least for now, seems to be pairs of joint hash that involved in the constraint?
    #"hashPairDumps" / Pointer(this.hashPairDumpOffset, Array(this.drivingConstraintHashInfoCount, JCNSConstraintDataTypeF_HashPairDump)),
)

JCNSHeaderV102 = Struct(
    "jcnsVer" / Int32ul,    # 0x00
    "id" / Bytes(4),        # 0x04 "jcns"
    "reserved_0x08" / Bytes(8),      # 0x08
    "constraintTypeArrayOffset" / Int64ul, # 0x10
    "reserved_0x18" / Bytes(8),     # 0x18
    "constraintDataPointerArrayOffset" / Int64ul, # 0x20
    "totalConstraintData" / Int64ul,   # 0x28
)

JCNSHeaderV102Size = 0x30

JCNSFileV102 = Struct(
    "header" / JCNSHeaderV102,
    "constraintTypeArray" / Pointer(this.header.constraintTypeArrayOffset, Array(this.header.totalConstraintData, Int8ul)),
    "constraintDataPointerArray" / Pointer(this.header.constraintDataPointerArrayOffset,
        Array(this.header.totalConstraintData, Int64ul)  # Array of offsets to constraint data
    ),
)

def hash_string(key):
    key_temp = bytearray()

    for char in key:
        key_temp += char.encode('utf-8')
        key_temp += b'\x00'  # Add null byte after each character

    return mmh3.hash_from_buffer(key_temp, seed=0xFFFFFFFF) & 0xFFFFFFFF

def remove_field_recursive(obj, field):
    if isinstance(obj, dict):
        obj.pop(field, None)
        for v in obj.values():
            remove_field_recursive(v, field)
    elif isinstance(obj, list):
        for item in obj:
            remove_field_recursive(item, field)

def read_jcns(filename):
    with open(filename, "rb") as f:
        data = f.read()
    
    file = JCNSFile.parse(data)
    remove_field_recursive(file, "_io")

    return file

def read_jcns_v102(filename):
    with open(filename, "rb") as f:
        file_data = f.read()
    
    file = JCNSFileV102.parse(file_data)
    
    # Parse constraint data on demand using offsets and types
    type_map = {
        0xA: JCNSConstraintDataTypeA,
        0xB: JCNSConstraintDataTypeB,
        0xC: JCNSConstraintDataTypeC,
        0xD: JCNSConstraintDataTypeD,
        0xF: JCNSConstraintDataTypeF,
    }
    
    # Create a seekable stream from file data
    stream = io.BytesIO(file_data)
    
    file.constraintData = []
    for i, constraint_type in enumerate(file.constraintTypeArray):
        offset = file.constraintDataPointerArray[i]
        parser = type_map.get(constraint_type)
        if parser and offset > 0:
            # Seek to offset and parse from stream
            stream.seek(offset)
            file.constraintData.append(parser.parse_stream(stream))
        else:
            file.constraintData.append(None)
    
    remove_field_recursive(file, "_io")

    print(json.dumps(file.constraintData, indent=2, default=str))

    return file

def write_value(construct, value, array, offset):
    bytes = construct.build(value)
    array[offset:offset + len(bytes)] = bytes

# Offset of field boneHdrOff from JCNS header (ver 29)
BONE_HDR_OFF_FIELD_OFFSET_VER_29 = 80

# Offset of field afterOffset from JCNS header (ver 29)
AFTER_OFFSET_FIELD_OFFSET_VER_29 = 88

# Offset of field fileSize from JCNS header (ver 29)
FILE_SIZE_FIELD_OFFSET_VER_29 = 96

OFFSET_1_FIELD_OFFSET_VER_29 = 160

CONSTRAINT_OPTION_TABLE_FIELD_OFFSET_VER_29 = 168

AFTER_DATA_BEFORE_BONE_HDR_OFFSET_VER_29 = 0

AFTER_DATA_OTHER_BONE_HDR_OFFSET_VER_29 = 8

AFTER_DATA_BONE_NAME_OFFSET_VER_29 = 16

OTHER_DATA_BONE_NAME_OFFSET_VER_29 = 8

def get_list_unique_constraint_pair(json_data):
    header_data = json_data["header"]

    hash_pairs = []
    
    for i in range(len(json_data["afterHeaders"]["boneData"])):
        after_data = json_data["afterHeaders"]["boneData"][i]
        source_hash = hash_string(after_data["drivenKey"]["drivenJointName"]["value"])

        other_bone_hdrs = after_data.get("driverJointHeaders", None)

        if other_bone_hdrs is not None:
            for other_bone_hdr in other_bone_hdrs:
                target_bone_name = other_bone_hdr["driverBoneName"]["value"]
                target_hash = hash_string(target_bone_name)

                hash_pairs.append({
                    "sourceJointHash": source_hash,
                    "targetJointHash": target_hash
                })

    return hash_pairs

def write_jcns(json_data, filename):
    if json_data["header"]["boneCount"] > 0:
        print("ERROR: Cannot pack JCNS with boneCount > 0. I don't know how to handle this yet")
        return

    hash_pairs = get_list_unique_constraint_pair(json_data)

    header_data = json_data["header"]
    header_data["jcnsVer"] = 29
    header_data["id"] = b"jcns"
    header_data["boneCount"] = 0
    header_data["afterCount"] = len(json_data["afterHeaders"]["boneData"])
    header_data["constraintOptionCount"] = len(hash_pairs)

    header = JCNSHeader.build(json_data["header"])
    final_buffer = bytearray(header)

    write_value(Int64ul, len(final_buffer), final_buffer, BONE_HDR_OFF_FIELD_OFFSET_VER_29)
    write_value(Int64ul, len(final_buffer), final_buffer, AFTER_OFFSET_FIELD_OFFSET_VER_29)

    before_bone_hdrs_write_queue = []
    other_bone_hdrs_write_queue = []
    string_write_queue = []

    # After headers
    for i in range(header_data["afterCount"]):
        after_data = json_data["afterHeaders"]["boneData"][i]
        after_hdr = after_data["drivenKey"]

        before_bone_hdrs = after_data.get("beforeBoneHdrs", None)
        other_bone_hdrs = after_data.get("driverJointHeaders", None)

        after_hdr["beforeHdrCount"] = 0 if before_bone_hdrs is None else len(before_bone_hdrs)
        after_hdr["driverJointCount"] = 0 if other_bone_hdrs is None else len(other_bone_hdrs)

        offset_before_bone_hdrs = len(final_buffer) + AFTER_DATA_BEFORE_BONE_HDR_OFFSET_VER_29
        offset_other_bone_hdrs = len(final_buffer) + AFTER_DATA_OTHER_BONE_HDR_OFFSET_VER_29

        if before_bone_hdrs is not None:
            before_bone_hdrs_write_queue.append({
                "beforeHeaders": after_data.get("beforeBoneHdrs", []),
                "offset": offset_before_bone_hdrs
            })

        if other_bone_hdrs is not None:
            other_bone_hdrs_write_queue.append({
                "otherHeaders": after_data.get("driverJointHeaders", []),
                "offset": offset_other_bone_hdrs
            })

        string_write_queue.append({
            "drivenJointName": after_hdr["drivenJointName"]["value"],
            "offset": len(final_buffer) + AFTER_DATA_BONE_NAME_OFFSET_VER_29
        })

        after_hdr["beforeBoneHdrOff"] = 0
        after_hdr["driverJointOff"] = 0
        after_hdr["drivenJointName"]["offset"] = 0
        after_hdr["hash"] = hash_string(after_hdr["drivenJointName"]["value"])

        # No choice, extremely retarded design
        after_data.update({
            "_": {
                "_": {
                    "header": header_data
                }
            }
        })

        final_buffer += JCNSBoneData.build(after_data)
        
        if before_bone_hdrs is None:
            write_value(Int64ul, 0, final_buffer, offset_before_bone_hdrs)

        if other_bone_hdrs is None:
            write_value(Int64ul, 0, final_buffer, offset_other_bone_hdrs)

    # Resolve before data
    for item in before_bone_hdrs_write_queue:
        offset_before = len(final_buffer)

        for before_hdr in item["beforeHeaders"]:
            before_hdr_data = BeforeBoneHdr.build(before_hdr)
            final_buffer += before_hdr_data

        write_value(Int64ul, offset_before, final_buffer, item["offset"])

    # Resolve other data
    for item in other_bone_hdrs_write_queue:
        offset_other = len(final_buffer)

        for other_hdr in item["otherHeaders"]:
            string_write_queue.append({
                "drivenJointName": other_hdr["driverBoneName"]["value"],
                "offset": len(final_buffer) + OTHER_DATA_BONE_NAME_OFFSET_VER_29
            })

            other_hdr["driverBoneName"]["offset"] = 0
            other_hdr["data"]["boneHash"] = hash_string(other_hdr["driverBoneName"]["value"])
            other_hdr_data = JCNSDriverJoint.build(other_hdr)

            final_buffer += other_hdr_data

        write_value(Int64ul, offset_other, final_buffer, item["offset"])

    # Resolve string data
    string_cache = []

    for item in string_write_queue:
        offset_string = -1

        for entry in string_cache:
            if entry["drivenJointName"] == item["drivenJointName"]:
                offset_string = entry["offset"]
                break

        if offset_string == -1:
            offset_string = len(final_buffer)
            string_data = item["drivenJointName"].encode("utf-16-le") + b"\x00\x00"
            final_buffer += string_data

            string_cache.append({
                "drivenJointName": item["drivenJointName"],
                "offset": offset_string
            })
        
        write_value(Int64ul, offset_string, final_buffer, item["offset"])

    # Write constraint option table
    offset_start_constraint_option_table = len(final_buffer)

    write_value(Int64ul, offset_start_constraint_option_table, final_buffer, CONSTRAINT_OPTION_TABLE_FIELD_OFFSET_VER_29)

    SIZE_EACH_OPTION_ENTRY = 16  # offset + enable each uint64

    offset_start_hash_pairs = offset_start_constraint_option_table + SIZE_EACH_OPTION_ENTRY * len(hash_pairs)

    for i in range(header_data["constraintOptionCount"]):
        offset_of_hash_pair = offset_start_hash_pairs + i * 8   # 2 uint32
        offset_hash_pair_bytes = Int64ul.build(offset_of_hash_pair)

        final_buffer += offset_hash_pair_bytes
        final_buffer += Int64ul.build(1)  # Enable, always 1

    for pair in hash_pairs:
        final_buffer += Int32ul.build(pair["sourceJointHash"])
        final_buffer += Int32ul.build(pair["targetJointHash"])

    file_size_final = len(final_buffer)
    offset_end_unknown = len(final_buffer)

    write_value(Int64ul, file_size_final, final_buffer, FILE_SIZE_FIELD_OFFSET_VER_29)
    write_value(Int64ul, offset_end_unknown, final_buffer, OFFSET_1_FIELD_OFFSET_VER_29)

    # For some reasons, it needs to be 4x byte of 0x00 padded
    final_buffer += b'\x00' * 4

    with open(filename, "wb") as f:
        f.write(final_buffer)

    return

def bytes_object_hook(obj):
    for k, v in obj.items():
        # Detect strings that look like Python bytes literals
        if isinstance(v, str) and v.startswith("b'") and v.endswith("'"):
            try:
                obj[k] = ast.literal_eval(v)
            except Exception:
                pass
    return obj

def main():
    parser = argparse.ArgumentParser(description="JCNS <-> JSON tool")
    subparsers = parser.add_subparsers(dest="command")

    unpack = subparsers.add_parser("unpack", help="Unpack JCNS to JSON")
    unpack.add_argument("jcns_file")
    unpack.add_argument("json_file")

    pack = subparsers.add_parser("pack", help="Pack JSON to JCNS")
    pack.add_argument("json_file")
    pack.add_argument("jcns_file")

    args = parser.parse_args()

    if args.command == "unpack":
        data = read_jcns(args.jcns_file)
        with open(args.json_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
    elif args.command == "pack":
        with open(args.json_file, "r", encoding="utf-8") as f:
            data = json.load(f, object_hook=bytes_object_hook)
        write_jcns(data, args.jcns_file)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()