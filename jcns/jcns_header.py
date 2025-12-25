"""
JCNS Header v1.02 handling module.
Contains header structure definition and header packing logic.
"""

import ast
from construct import Struct, Int32ul, Int64ul, Bytes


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


def pack_header(header_data: dict, offsets: dict) -> bytes:
    """
    Pack the JCNS header.
    
    Args:
        header_data: The header data dictionary
        offsets: Dictionary containing:
            - constraintTypeArrayOffset
            - constraintDataPointerArrayOffset
    
    Returns:
        Packed header bytes
    """
    reserved_0x08 = header_data.get("reserved_0x08", b'\x00' * 8)
    reserved_0x18 = header_data.get("reserved_0x18", b'\x00' * 8)
    if isinstance(reserved_0x08, str):
        reserved_0x08 = ast.literal_eval(reserved_0x08)
    if isinstance(reserved_0x18, str):
        reserved_0x18 = ast.literal_eval(reserved_0x18)
    
    return JCNSHeaderV102.build({
        "jcnsVer": header_data.get("jcnsVer", 102),
        "id": b'jcns',
        "reserved_0x08": reserved_0x08,
        "constraintTypeArrayOffset": offsets.get("constraintTypeArrayOffset", 0),
        "reserved_0x18": reserved_0x18,
        "constraintDataPointerArrayOffset": offsets.get("constraintDataPointerArrayOffset", 0),
        "totalConstraintData": header_data.get("totalConstraintData", 0),
    })
