"""
JCNS Constraint Type F handling module.
Contains struct definitions and context building for TypeF constraints.
"""

from types import SimpleNamespace
from typing import BinaryIO
from construct import (
    Struct,
    Int32ul,
    Int16ul,
    Int64ul,
    Bytes,
    this,
    Pointer,
    Array,
    Int8ul,
    Float32l,
)

from jcns_shared import CStringUtf16, hash_string, encode_utf16_string, align_to


# ============================================================
# TypeF Struct Definitions
# ============================================================

JCNSConstraintDataTypeF_Array1_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array2_1_Entry = Struct(
    "unk0" / Bytes(24),
)

# Struct without Pointers for building (ignores pointer fields)
JCNSConstraintDataTypeF_SourceJointSourcingDataFixed = Struct(
    "reserved_0x00" / Bytes(8),
    "jointNameOffset" / Int64ul,
    "jointHashIndexLookup" / Int32ul,
    "int2" / Int32ul,
    "reserved_0x18" / Int8ul,
    "reserved_0x19" / Int8ul,
    "sourceAxis" / Int8ul,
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
)

# Inherits fixed fields and adds Pointer
JCNSConstraintDataTypeF_SourceJointSourcingData = Struct(
    "content" / JCNSConstraintDataTypeF_SourceJointSourcingDataFixed,
    "jointName" / Pointer(this.content.jointNameOffset, CStringUtf16()),
)

JCNSConstraintDataTypeF_SourceJointSourcingDataSize = 0x48

JCNSConstraintDataTypeF_DrivingConstraintDataFixed = Struct(
    "offset_0x00" / Int64ul,
    "sourceJointSourcingDatasOffset" / Int64ul,
    "jointNameOffset" / Int64ul,
    "offset_0x18" / Int64ul,
    "jointHashLookupIndex" / Int32ul,
    "jointHash" / Int32ul,
    "reserved_0x28" / Int32ul,
    "count1" / Int8ul,
    "sourceJointCount" / Int8ul,
    "reserved_0x2E" / Int8ul,       # Some kind of bitflags. 17 mumbo jumbo, 49 for Asura is OKAY
    "applyDestination" / Int8ul,
    "reserved_0x30" / Int8ul,
    "reserved_0x31" / Int8ul,
    "reserved_0x32" / Bytes(10),
    "reserved_0x3C" / Float32l,
    "reserved_0x40" / Bytes(9),
    "applyAxis" / Int8ul,
    "reserved_0x4A" / Int8ul,
    "reserved_0x4B" / Int8ul,
    "reserved_0x4C" / Int8ul,
    "reserved_0x4D" / Int8ul,
    "reserved_0x4E" / Int8ul,
    "reserved_0x4F" / Int8ul,
)

# Inherits fixed fields and adds Pointer fields
JCNSConstraintDataTypeF_DrivingConstraintData = Struct(
    "content" / JCNSConstraintDataTypeF_DrivingConstraintDataFixed,
    "array1" / Pointer(this.content.offset_0x00, Array(this.content.count1, JCNSConstraintDataTypeF_Array2_1_Entry)),
    "sourceJointSourcingDatas" / Pointer(this.content.sourceJointSourcingDatasOffset, Array(this.content.sourceJointCount, JCNSConstraintDataTypeF_SourceJointSourcingData)),
    "targetJointName" / Pointer(this.content.jointNameOffset, CStringUtf16())
)

JCNSConstraintDataTypeF_DrivingConstraintDataSize = 0x50

JCNSConstraintDataTypeF_Array3_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array8_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array13_Entry = Struct(
    "unk0" / Bytes(16),
)

JCNSConstraintDataTypeF_Array13_EntrySize = 0x10

JCNSConstraintDataTypeF_TargetConstraintHashFixed = Struct(
    "offset" / Int64ul,
    "sourceHashCount" / Int64ul
)

JCNSConstraintDataTypeF_TargetConstraintHash = Struct(
    "content" / JCNSConstraintDataTypeF_TargetConstraintHashFixed,
    "targetJointHash" / Pointer(this.content.offset, Int32ul),
    "sourceHashes" / Pointer(this.content.offset + 4, Array(this.content.sourceHashCount, Int32ul)),
)

JCNSConstraintDataTypeF_HashPair = Struct(
    "targetHash" / Int32ul,
    "sourceHash" / Int32ul,
)

JCNSConstraintDataTypeF_TargetConstraintHashSize = 0x10

JCNSConstraintDataTypeFFixed = Struct(
    "array1_0x00" / Int64ul,                          # 0x00
    "drivingConstraintDatasOffset" / Int64ul,         # 0x08
    "array3_0x10" / Int64ul,                          # 0x10
    "array4_0x18" / Int64ul,                          # 0x18
    "array5_0x20" / Int64ul,                          # 0x20
    "array6_0x28" / Int64ul,                          # 0x28
    "array7_0x30" / Int64ul,                          # 0x30
    "array8_0x38" / Int64ul,                          # 0x38
    "array9_0x40" / Int64ul,                          # 0x40
    "array10_0x48" / Int64ul,                         # 0x48
    "array11_0x50" / Int64ul,                         # 0x50
    "array12_0x58" / Int64ul,                         # 0x58
    "array13_0x60" / Int64ul,                         # 0x60
    "drivingConstraintHashInfosOffset" / Int64ul,     # 0x68
    "hashLookupTableOffset" / Int64ul,                # 0x70
    "var16_0x78" / Int64ul,                           # 0x78
    "hashLookupTableCount" / Int16ul,                 # 0x80
    "reserved_0x82" / Bytes(2),                       # 0x82
    "unkArray1Count" / Int16ul,                       # 0x84
    "drivingConstraintDataCount" / Int16ul,           # 0x86
    "drivingConstraintHashInfoCount" / Int16ul,       # 0x88
    "unkArray3Count" / Int16ul,                       # 0x8A
    "unkUnkCount" / Int16ul,                          # 0x8C
    "unkUnkCount2" / Int16ul,                         # 0x8E
    "unkArray8Count" / Int16ul,                       # 0x90
    "isVar16OffsetOrNot" / Int8ul,                    # 0x92
    "reserved_0x93" / Int8ul,                         # 0x93
    "reserved_0x94" / Int16ul,                        # 0x94
    "unkArray10Count" / Int16ul,                      # 0x96
    "reserved_0x98" / Bytes(2),                       # 0x98
    "unkArray13Count" / Int16ul,                      # 0x9A
    "unk_0x9C" / Int8ul,                              # 0x9C
    "unk_0x9D" / Int8ul,                              # 0x9D
    "reserved_0xA0" / Int16ul,                        # 0xA0
)

JCNSConstraintDataTypeF = Struct(
    "content" / JCNSConstraintDataTypeFFixed,
    "array1" / Pointer(this.content.array1_0x00, Array(this.content.unkArray1Count, JCNSConstraintDataTypeF_Array1_Entry)),
    "drivingConstraintDatas" / Pointer(this.content.drivingConstraintDatasOffset, Array(this.content.drivingConstraintDataCount, JCNSConstraintDataTypeF_DrivingConstraintData)),
    "array3" / Pointer(this.content.array3_0x10, Array(this.content.unkArray3Count, JCNSConstraintDataTypeF_Array3_Entry)),
    "array8" / Pointer(this.content.array8_0x38, Array(this.content.unkArray8Count, JCNSConstraintDataTypeF_Array8_Entry)),
    "drivingConstraintHashInfos" / Pointer(this.content.drivingConstraintHashInfosOffset, Array(this.content.drivingConstraintHashInfoCount, JCNSConstraintDataTypeF_TargetConstraintHash)),
    "hashLookupTable" / Pointer(this.content.hashLookupTableOffset, Array(this.content.hashLookupTableCount, Int32ul)),
)

JCNSConstraintDataTypeFSize = 0xA2


# ============================================================
# TypeF Build Context
# ============================================================

class ConstraintDataFBuildContext:
    """
    Builds the nested context for a TypeF constraint from constraint data.
    This context contains all the information needed to write TypeF constraints
    to binary format, including nested data, offsets, and hash information.
    """

    def __init__(self, cdata, constraint_index, constraint_data_offset, current_offset, strict_mode=True):
        """
        Initialize and build the context.

        Args:
            cdata: The constraint data dictionary
            constraint_index: Index of this constraint in the constraint array
            constraint_data_offset: Offset where this constraint data is written
            current_offset: Current position in the binary stream
            strict_mode: If True, raises exceptions for unknown arrays with counts > 0
        """
        self.constraintIndex = constraint_index
        self.baseOffset = constraint_data_offset
        self.current_offset = current_offset

        # Check for unknown array counts
        if strict_mode:
            if cdata.get("unkArray3Count", 0) > 0:
                raise ValueError(f"Constraint {constraint_index}: unkArray3Count > 0 is not supported")
            if cdata.get("unkArray10Count", 0) > 0:
                raise ValueError(f"Constraint {constraint_index}: unkArray10Count > 0 is not supported")
            if cdata.get("unkArray1Count", 0) > 0:
                raise ValueError(f"Constraint {constraint_index}: unkArray1Count > 0 is not supported")
            if cdata.get("unkArray8Count", 0) > 0:
                raise ValueError(f"Constraint {constraint_index}: unkArray8Count > 0 is not supported")

        # Build hash lookup table first (needed for indices)
        self._build_hash_lookup_table(cdata)

        # Build driving constraint data info
        self._build_driving_constraint_data(cdata)

        # Build string offsets
        self._build_string_offsets(cdata)

        # Build hash info entries
        self._build_hash_infos(cdata)

        # Build hash pairs
        self._build_hash_lookup_table_fin()

        # Build array1 offset
        self._build_array1_offset(cdata)

        # Build array13 offset (allocate space for dummy array13 entry)
        self._build_array13_offset(cdata)

        # Build array3 offset (placeholder: point to array13 for now)
        self._build_array3_offset(cdata)

    def _build_hash_lookup_table(self, cdata):
        """
        Build the hash lookup table from all unique bone hashes found in constraints.
        Also creates a reverse mapping (hash -> index) for use in jointHashLookupIndex and int1.
        
        This table maps: hashLookupTable[index] = bone_hash
        """
        # Collect all unique bone hashes (both target and source)
        unique_hashes = set()
        
        for driving_data in cdata.get("drivingConstraintDatas", []):
            # Add target bone hash
            target_joint_name = driving_data.get("targetJointName", "")
            unique_hashes.add(hash_string(target_joint_name))
            
            # Add source bone hashes
            for source_data in driving_data.get("sourceJointSourcingDatas", []):
                source_joint_name = source_data.get("jointName", "")
                unique_hashes.add(hash_string(source_joint_name))
        
        # Sort for consistent ordering and create index mapping
        sorted_hashes = sorted(list(unique_hashes))
        self.hashLookupTable = sorted_hashes
        
        # Create reverse mapping: hash -> index
        self.hash_to_index = {h: idx for idx, h in enumerate(sorted_hashes)}

    def _build_array1_offset(self, cdata):
        """Build array1 offset allocation.
        
        Currently a placeholder: array1 is empty, so offset points to driving constraint data.
        
        TODO: When array1 data is implemented, allocate space for array1 entries here.
        """
        # Placeholder: array1 is empty, so point to the same location as driving constraint data
        self.array1Offset = self.drivingConstraintDatasOffset

    def _build_array13_offset(self, cdata):
        """Build array13 offset allocation.
        
        Currently allocates space for 1 dummy array13 entry (filled with zeros).
        Each array13 entry is 16 bytes (JCNSConstraintDataTypeF_Array13_Entry).
        """
        # Allocate space for 1 dummy array13 entry
        self.array13Offset = self.current_offset
        self.array13Count = 1
        # Each entry is 16 bytes
        self.current_offset += self.array13Count * JCNSConstraintDataTypeF_Array13_EntrySize
        self.current_offset = align_to(self.current_offset)

    def _build_array3_offset(self, cdata):
        """Build array3 offset allocation.
        
        Placeholder: array3 points to array13 for now.
        
        TODO: When array3 data is implemented, allocate space for array3 entries here.
        """
        # Placeholder: array3 points to array13
        self.array3Offset = self.array13Offset

    def _build_driving_constraint_data(self, cdata):
        """Build driving constraint data information with hash lookup table indices.
        
        Layout:
        - All drivingConstraintData structs first (consecutive)
        - Then all sourceJointSourcingData blocks (consecutive, sequential)
        """
        self.drivingDataInfo = []

        driving_constraint_data = cdata.get("drivingConstraintDatas", [])
        driving_count = len(driving_constraint_data)
        if driving_count > 0:
            self.drivingConstraintDatasOffset = self.current_offset
            self.drivingDataInfo = []

            # Reserve space for all driving constraint data structs
            self.current_offset += driving_count * JCNSConstraintDataTypeF_DrivingConstraintDataSize

            # Now allocate space for ALL sourceJointSourcingData sequentially
            first_sourcing_offset = self.current_offset
            sourcing_offset = first_sourcing_offset
            
            for j, driving_data in enumerate(driving_constraint_data):
                driving_info = SimpleNamespace(index=j)
                
                # Get target joint hash and convert to index
                target_joint_name = driving_data.get("targetJointName", "")
                target_joint_hash = hash_string(target_joint_name)
                driving_info.targetJointHash = target_joint_hash
                driving_info.targetHashIndex = self.hash_to_index.get(target_joint_hash, 0)
                
                driving_info.sourceJointHashes = []
                driving_info.sourceHashIndices = []

                target_joints = driving_data.get("sourceJointSourcingDatas", [])
                target_count = len(target_joints)
                if target_count > 0:
                    # Point to sequential sourcing data
                    driving_info.sourceJointSourcingDatasOffset = sourcing_offset
                    target_size = target_count * JCNSConstraintDataTypeF_SourceJointSourcingDataSize
                    sourcing_offset += target_size

                    for target_data in target_joints:
                        target_joint_name = target_data.get("jointName", "")
                        target_hash = hash_string(target_joint_name)
                        driving_info.sourceJointHashes.append(target_hash)
                        # Get index for this source joint hash
                        source_index = self.hash_to_index.get(target_hash, 0)
                        driving_info.sourceHashIndices.append(source_index)

                self.drivingDataInfo.append(vars(driving_info))

            # Update current offset to after all sourcing data
            self.current_offset = sourcing_offset
            self.current_offset = align_to(self.current_offset)
            
            # Store the first sourcing offset for reserved_0xA2
            self.firstSourcingDataOffset = first_sourcing_offset if sourcing_offset > first_sourcing_offset else 0

    def _build_string_offsets(self, cdata):
        """Build string offset mappings"""
        self.stringOffsets = {}

        string_offset = self.current_offset
        seen_strings = {}

        def build_string_offset_map(s):
            nonlocal string_offset
            if s and s not in seen_strings:
                self.stringOffsets[s] = string_offset
                string_bytes = encode_utf16_string(s)
                seen_strings[s] = True
                string_offset += len(string_bytes)

        if "drivingConstraintDatas" in cdata:
            for driving_data in cdata["drivingConstraintDatas"]:
                source_name = driving_data.get("targetJointName", "")
                build_string_offset_map(source_name)

                if "sourceJointSourcingDatas" in driving_data:
                    for target_data in driving_data["sourceJointSourcingDatas"]:
                        target_name = target_data.get("jointName", "")
                        build_string_offset_map(target_name)

        self.current_offset = align_to(string_offset)

    def _build_hash_infos(self, cdata):
        """Build hash info entries and hash pairs"""
        # Build unique hash info entries from drivingDataInfo
        driver_hash_to_info = {}

        for driving_info_dict in self.drivingDataInfo:
            target_hash = driving_info_dict.get("targetJointHash", 0)
            source_hashes = driving_info_dict.get("sourceJointHashes", [])

            if target_hash not in driver_hash_to_info:
                driver_hash_to_info[target_hash] = {
                    "targetHash": target_hash,
                    "sourceHashes": set()
                }

            # Accumulate all target hashes for this driver
            driver_hash_to_info[target_hash]["sourceHashes"].update(source_hashes)

        # Build the hash infos list
        self.drivingConstraintHashInfos = []
        hash_count = len(driver_hash_to_info)

        if hash_count > 0:
            # Place hash info structures first
            self.drivingConstraintHashInfosOffset = self.current_offset

            hash_info_size = hash_count * JCNSConstraintDataTypeF_TargetConstraintHashSize
            self.current_offset += hash_info_size
            self.current_offset = align_to(self.current_offset)

            # Now hash list data comes after hash info structures
            hash_list_offset = self.current_offset

            # NOTE: Hashes are reversed
            for target_hash, info in sorted(driver_hash_to_info.items()):
                source_hashes = sorted(list(info["sourceHashes"]))
                hash_count_for_this_driver = len(source_hashes)

                self.drivingConstraintHashInfos.append({
                    "offset": hash_list_offset,
                    "sourceHashCount": hash_count_for_this_driver,
                    "targetJointHash": target_hash,
                    "sourceHashes": source_hashes,
                })

                # Each hash entry is 4 bytes (Int32ul), plus 4 bytes for target hash
                hash_list_offset += (1 + len(source_hashes)) * 4

            # Update current_offset to account for all hash list data
            self.current_offset = hash_list_offset
            self.current_offset = align_to(self.current_offset)

        # Update cdata with built hash infos
        cdata["drivingConstraintHashInfos"] = self.drivingConstraintHashInfos
        cdata["drivingConstraintHashInfoCount"] = len(self.drivingConstraintHashInfos)

    def _build_hash_lookup_table_fin(self):
        if len(self.hashLookupTable) > 0:
            self.hashLookupTableOffset = self.current_offset
            # Each pair is 2 Int32ul (8 bytes)
            self.current_offset += len(self.hashLookupTable) * 4


# ============================================================
# TypeF Binary Writing Functions
# ============================================================

def _pack_source_joint_sourcing_data(data, joint_name_offset, jointHashIndexLookup=0):
    """Pack a single TargetJointSourcingData entry
    
    Args:
        data: Source joint sourcing data entry
        joint_name_offset: Offset to the joint name string
        int1_index: Index into hash lookup table for this source bone (replaces int1)
    """
    import ast
    
    reserved_0x00 = data.get("reserved_0x00", b'\x00' * 8)
    if isinstance(reserved_0x00, str):
        reserved_0x00 = ast.literal_eval(reserved_0x00)

    data = data['content']
    
    return JCNSConstraintDataTypeF_SourceJointSourcingDataFixed.build({
        "reserved_0x00": reserved_0x00,
        "jointNameOffset": joint_name_offset,
        "jointHashIndexLookup": jointHashIndexLookup,
        "int2": data.get("int2", 0),
        "reserved_0x18": data.get("reserved_0x18", 0),
        "sourceAxis": data.get("sourceAxis", 0),
        "reserved_0x19": data.get("reserved_0x19", 0),
        "reserved_0x1B": data.get("reserved_0x1B", 0),
        "int4": data.get("int4", 0),
        "inputMin": data.get("inputMin", 0.0),
        "inputCurrent": data.get("inputCurrent", 0.0),
        "inputMax": data.get("inputMax", 0.0),
        "outputMin": data.get("outputMin", 0.0),
        "outputCurrent": data.get("outputCurrent", 0.0),
        "outputMax": data.get("outputMax", 0.0),
        "f1": data.get("f1", 0.0),
        "f2": data.get("f2", 0.0),
        "f3": data.get("f3", 0.0),
        "f4": data.get("f4", 0.0),
    })


def _pack_driving_constraint_data(data, offsets, string_offsets=None):
    """Pack a single DrivingConstraintData entry
    
    Note: jointHashLookupIndex should be the index into hash lookup table for the target bone.
    This is now passed via offsets["targetHashIndex"].
    """
    import ast
    
    if string_offsets is None:
        string_offsets = {}

    # sourceJointCount should be the length of sourceJointSourcingDatas
    target_joint_count = len(data.get("sourceJointSourcingDatas", []))

    # Content dive
    data = data['content']
    
    reserved_0x32 = data.get("reserved_0x32", b'\x00' * 10)
    reserved_0x40 = data.get("reserved_0x40", b'\x00' * 9)
    if isinstance(reserved_0x32, str):
        reserved_0x32 = ast.literal_eval(reserved_0x32)
    if isinstance(reserved_0x40, str):
        reserved_0x40 = ast.literal_eval(reserved_0x40)
    
    offset_0 = offsets.get("offset_0x00", 0)
    offset_18 = offsets.get("offset_0x18", 0)

    if offset_0 != 0:
        print(f"DrivingConstraintData offset_0x00 is not zero: {offset_0}. It will be set to zero")
        offset_0 = 0

    if offset_18 != 0:
        print(f"DrivingConstraintData offset_0x18 is not zero: {offset_18}. It will be set to zero")
        offset_18 = 0

    return JCNSConstraintDataTypeF_DrivingConstraintDataFixed.build({
        "offset_0x00": offset_0,
        "sourceJointSourcingDatasOffset": offsets.get("sourceJointSourcingDatasOffset", 0),
        "jointNameOffset": offsets.get("jointNameOffset", 0),
        "offset_0x18": offset_18,
        "jointHashLookupIndex": offsets.get("targetHashIndex", 0),
        "jointHash": offsets.get("targetJointHash", 0),
        "reserved_0x28": data.get("reserved_0x28", 0),
        "count1": data.get("count1", 0),
        "sourceJointCount": target_joint_count,
        "reserved_0x2E": data.get("reserved_0x2E", 0),
        "reserved_0x30": data.get("reserved_0x30", 0),
        "reserved_0x31": data.get("reserved_0x31", 0),
        "reserved_0x32": reserved_0x32,
        "reserved_0x3C": data.get("reserved_0x3C", 0.0),
        "reserved_0x40": reserved_0x40,
        "applyDestination": data.get("applyDestination", 0),
        "reserved_0x4A": data.get("reserved_0x4A", 0),
        "reserved_0x4B": data.get("reserved_0x4B", 0),
        "reserved_0x4C": data.get("reserved_0x4C", 0),
        "reserved_0x4D": data.get("reserved_0x4D", 0),
        "applyAxis": data.get("applyAxis", 0),
        "reserved_0x4E": data.get("reserved_0x4E", 0),
        "reserved_0x4F": data.get("reserved_0x4F", 0),
    })


def _pack_target_constraint_hash(data, offset):
    """Pack a single targetConstraintHash entry"""
    return JCNSConstraintDataTypeF_TargetConstraintHashFixed.build({
        "offset": offset,
        "sourceHashCount": data.get("sourceHashCount", 0),
    })

def _pack_jcns_constraint_data_f_fixed(context: ConstraintDataFBuildContext, cdata: dict) -> bytes:
    """
    Pack the fixed part of a TypeF constraint data structure.
    
    Args:
        context: ConstraintDataFBuildContext instance containing offset information
        cdata: Constraint data dictionary
    
    Returns:
        Bytes representing the fixed TypeF constraint structure (0xAC bytes)
    """
    import ast

    cdata = cdata['content']
    
    # Get reserved field values from cdata, convert strings to bytes if needed
    reserved_0x82 = cdata.get("reserved_0x82", b'\x00' * 2)
    reserved_0x8C = cdata.get("reserved_0x8C", b'\x00' * 4)
    reserved_0x96 = cdata.get("reserved_0x96", b'\x00\x00\x00\x00\x01\x00\x00\x01')
    reserved_0xA2 = cdata.get("reserved_0xA2", b'\x00' * 8)
    
    if isinstance(reserved_0x82, str):
        reserved_0x82 = ast.literal_eval(reserved_0x82)
    if isinstance(reserved_0x8C, str):
        reserved_0x8C = ast.literal_eval(reserved_0x8C)
    if isinstance(reserved_0x96, str):
        reserved_0x96 = ast.literal_eval(reserved_0x96)
    
    return JCNSConstraintDataTypeFFixed.build({
        "array1_0x00": context.array1Offset,
        "drivingConstraintDatasOffset": context.drivingConstraintDatasOffset,
        "array3_0x10": context.array3Offset,
        "array4_0x18": cdata.get("array4_0x18", 0),
        "array5_0x20": cdata.get("array5_0x20", 0),
        "array6_0x28": cdata.get("array6_0x28", 0),
        "array7_0x30": cdata.get("array7_0x30", 0),
        "array8_0x38": cdata.get("array8_0x38", 0),
        "array9_0x40": cdata.get("array9_0x40", 0),
        "array10_0x48": cdata.get("array10_0x48", 0),
        "array11_0x50": cdata.get("array11_0x50", 0),
        "array12_0x58": cdata.get("array12_0x58", 0),
        "array13_0x60": context.array13Offset,
        "drivingConstraintHashInfosOffset": context.drivingConstraintHashInfosOffset,
        "hashLookupTableOffset": context.hashLookupTableOffset,
        "var16_0x78": cdata.get("var16_0x78", 0),
        "hashLookupTableCount": len(context.hashLookupTable),
        "reserved_0x82": reserved_0x82,
        "unkArray1Count": cdata.get("unkArray1Count", 0),
        "drivingConstraintDataCount": len(context.drivingDataInfo),
        "drivingConstraintHashInfoCount": len(context.drivingConstraintHashInfos),
        "unkArray3Count": context.array13Count,
        "reserved_0x8C": reserved_0x8C,
        "unkArray8Count": cdata.get("unkArray8Count", 0),
        "isVar16OffsetOrNot": cdata.get("isVar16OffsetOrNot", 0),
        "reserved_0x93": cdata.get("reserved_0x93", 0),
        "reserved_0x94": cdata.get("reserved_0x94", 0),
        "reserved_0x96": reserved_0x96,
        "unkArray10Count": cdata.get("unkArray10Count", 0),
        "reserved_0xA2": reserved_0xA2[:8],
        "unkUnkCount": 0, #cdata.get("unkUnkCount", 0),
        "unkUnkCount2": 0, #cdata.get("unkUnkCount2", 0),
        "sourcingDataArrayOffset": context.firstSourcingDataOffset,
        "reserved_0xA0": cdata.get("reserved_0xA0", 0),
        "unkArray13Count": context.array13Count,
        "unk_0x9C": cdata.get("unk_0x9C", 0),
        "unk_0x9D": cdata.get("unk_0x9D", 0),
        "reserved_0x98": cdata.get("reserved_0x98", b'\x00' * 2),
    })

def write_constraint_data_f(stream: BinaryIO, context: ConstraintDataFBuildContext, cdata: dict, offset_data) -> None:
    """
    Write data for a TypeF constraint to the stream.
    
    This function writes:
    - DrivingConstraintDatas with sourceJointSourcingDatas
    - String data (joint names)
    - DrivingConstraintHashInfos
    - Hash pairs
    
    Args:
        stream: BytesIO stream to write to
        context: ConstraintDataFBuildContext instance
        cdata: Constraint data dictionary
    """
    stream.seek(offset_data)
    # Write fixed part of TypeF constraint data
    fixed_block = _pack_jcns_constraint_data_f_fixed(context, cdata)
    stream.write(fixed_block)

    # Write drivingConstraintDatas with sourceJointSourcingDatas
    if hasattr(context, "drivingConstraintDatasOffset"):
        stream.seek(context.drivingConstraintDatasOffset)
        
        for driving_idx, driving_data in enumerate(cdata.get("drivingConstraintDatas", [])):
            driving_info = context.drivingDataInfo[driving_idx]
            
            source_name = driving_data.get("targetJointName", "")
            source_name_offset = context.stringOffsets.get(source_name, 0)
            
            driving_offsets = {
                "sourceJointSourcingDatasOffset": driving_info.get("sourceJointSourcingDatasOffset", 0),
                "jointNameOffset": source_name_offset,
                "targetJointHash": driving_info.get("targetJointHash", 0),
                "targetHashIndex": driving_info.get("targetHashIndex", 0),
            }

            driving_block = _pack_driving_constraint_data(driving_data, driving_offsets, context.stringOffsets)
            stream.write(driving_block)

        for driving_idx, driving_data in enumerate(cdata.get("drivingConstraintDatas", [])):
            driving_info = context.drivingDataInfo[driving_idx]

            # Write sourceJointSourcingDatas at their specified offsets
            if driving_info.get("sourceJointSourcingDatasOffset"):
                stream.seek(driving_info.get("sourceJointSourcingDatasOffset"))
                
                source_indices = driving_info.get("sourceHashIndices", [])
                for source_idx, source_data in enumerate(driving_data.get("sourceJointSourcingDatas", [])):
                    source_name = source_data.get("jointName", "")
                    source_name_offset = context.stringOffsets.get(source_name, 0)
                    source_hash_lookup_index = source_indices[source_idx] if source_idx < len(source_indices) else 0
                    
                    source_block = _pack_source_joint_sourcing_data(source_data, source_name_offset, source_hash_lookup_index)
                    stream.write(source_block)
    
    # Write strings
    string_offsets_list = sorted(context.stringOffsets.items(), key=lambda x: x[1])
    for string_value, string_offset in string_offsets_list:
        stream.seek(string_offset)
        string_bytes = encode_utf16_string(string_value)
        stream.write(string_bytes)
    
    # Write drivingConstraintHashInfos
    if hasattr(context, "drivingConstraintHashInfosOffset"):
        stream.seek(context.drivingConstraintHashInfosOffset)
        for hash_info in cdata.get("drivingConstraintHashInfos", []):
            hash_offset = hash_info.get("offset", 0)
            hash_block = _pack_target_constraint_hash(hash_info, hash_offset)
            stream.write(hash_block)

        for hash_info in cdata.get("drivingConstraintHashInfos", []):
            # Write target joint hash and source hashes at their specified offsets
            if hash_info.get("offset"):
                stream.seek(hash_info.get("offset"))
                
                # Write target hash
                stream.write(Int32ul.build(hash_info.get("targetJointHash", 0)))
                
                # Write source hashes
                for source_hash in hash_info.get("sourceHashes", []):
                    stream.write(Int32ul.build(source_hash))
    
    # Write hash lookup table
    if hasattr(context, "hashLookupTableOffset"):
        stream.seek(context.hashLookupTableOffset)
        for target_hash in context.hashLookupTable:
            stream.write(Int32ul.build(target_hash))
    
    # Write array13 (currently 1 dummy entry of 16 bytes filled with zeros)
    if hasattr(context, "array13Offset"):
        stream.seek(context.array13Offset)
        # Write 1 × 16-byte dummy array13 entry (all zeros)
        stream.write(b'\x00' * JCNSConstraintDataTypeF_Array13_EntrySize)
