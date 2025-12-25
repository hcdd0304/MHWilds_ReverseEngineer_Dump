"""
JCNS Constraint Types A, B, C, D - Unknown/Unimplemented types.
Contains struct definitions for constraint types that don't yet have proper parsers or writers.
"""

from construct import Struct, Int64ul, Bytes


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
