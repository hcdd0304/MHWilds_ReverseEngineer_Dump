"""
JCNS File v1.02 structure and I/O operations.
Contains the main file structure definition and functions for reading/writing JCNS files.
"""

import io
from typing import BinaryIO, Optional, Dict, List
from construct import Struct, Array, Int64ul, Pointer, this

from jcns_header import JCNSHeaderV102
from jcns_constraint_types_unknown import (
    JCNSConstraintDataTypeA,
    JCNSConstraintDataTypeB,
    JCNSConstraintDataTypeC,
    JCNSConstraintDataTypeD,
)
from jcns_constraint_type_f import JCNSConstraintDataTypeF, write_constraint_data_f


JCNSFileV102 = Struct(
    "header" / JCNSHeaderV102,
    "constraintTypeArray" / Pointer(this.header.constraintTypeArrayOffset, 
        Array(this.header.totalConstraintData, Int64ul)),
    "constraintDataPointerArray" / Pointer(this.header.constraintDataPointerArrayOffset,
        Array(this.header.totalConstraintData, Int64ul)  # Array of offsets to constraint data
    ),
)


def get_type_parser(constraint_type: int):
    """
    Get the struct parser for a given constraint type.
    
    Args:
        constraint_type: The constraint type byte (0xA, 0xB, 0xC, 0xD, 0xF)
    
    Returns:
        The construct Struct for that type, or None if unknown
    """
    type_map = {
        0xA: JCNSConstraintDataTypeA,
        0xB: JCNSConstraintDataTypeB,
        0xC: JCNSConstraintDataTypeC,
        0xD: JCNSConstraintDataTypeD,
        0xF: JCNSConstraintDataTypeF,
    }
    return type_map.get(constraint_type)


def parse_constraint_data(stream: BinaryIO, constraint_types: List[int], constraint_offsets: List[int]) -> List[Optional[dict]]:
    """
    Parse constraint data from a file stream.
    
    Args:
        stream: BytesIO stream containing file data
        file_data: Raw file data bytes
        constraint_types: List of constraint type bytes
        constraint_offsets: List of offsets where each constraint data is located
    
    Returns:
        List of parsed constraint data dictionaries (or None if type unknown)
    """
    constraint_data = []
    
    for i, constraint_type in enumerate(constraint_types):
        offset = constraint_offsets[i]
        parser = get_type_parser(constraint_type)
        
        if parser and offset > 0:
            stream.seek(offset)
            constraint_data.append(parser.parse_stream(stream))
        else:
            constraint_data.append(None)
        
        constraint_data[-1]["constraint_type"] = constraint_type
    
    return constraint_data

def parse_jcns_file_v102(stream: BinaryIO):
    """
    Parse a JCNS v1.02 file from a BytesIO stream.
    
    Args:
        stream: BytesIO stream containing the JCNS file data
    Returns:
        Parsed JCNSFileV102 structure
    """
    file_raw = JCNSFileV102.parse_stream(stream)
    file_raw.constraintData = parse_constraint_data(stream, file_raw.constraintTypeArray, file_raw.constraintDataPointerArray)
    
    return file_raw
        
def validate_constraint_type_for_writing(constraint_type: int) -> None:
    """
    Validate that a constraint type can be written to a file.
    
    Args:
        constraint_type: The constraint type byte
    
    Raises:
        NotImplementedError: If the type doesn't have a writer implementation
    """
    if constraint_type in (0xA, 0xB, 0xC, 0xD):
        raise NotImplementedError(
            f"Constraint type 0x{constraint_type:X} is not supported for packing "
            "(unclear data structure)"
        )
    elif constraint_type not in (0xF,):
        raise NotImplementedError(f"Unknown constraint type 0x{constraint_type:X}")


# ============================================================
# File-level Build Context
# ============================================================

class JCNSFileV102BuildContext:
    """
    Builds the complete file structure context from constraint data.
    This context contains all offset and layout information needed to write
    a JCNS v1.02 file to binary format.
    """
    
    def __init__(self, header: dict, constraint_types: List[int], constraint_data_list: List[dict], 
                 strict_mode: bool = True):
        """
        Initialize and build the file context.
        
        Args:
            header: The header dictionary from JSON
            constraint_types: List of constraint type bytes
            constraint_data_list: List of constraint data dictionaries
            strict_mode: If True, raises exceptions for unknown arrays with counts > 0
        """
        from jcns_shared import align_to
        from jcns_header import JCNSHeaderV102Size
        from jcns_constraint_type_f import (
            ConstraintDataFBuildContext,
            JCNSConstraintDataTypeFSize,
        )
        
        self.header = header
        self.constraint_types = constraint_types
        self.constraint_data_list = constraint_data_list
        self.total_constraints = len(constraint_types)
        self.nested_data_info = {}  # Maps constraint index to nested info
        
        # ============================================================
        # Calculate layout and offsets
        # ============================================================
        
        header_size = JCNSHeaderV102Size
        constraint_type_array_size = self.total_constraints
        constraint_pointer_array_size = self.total_constraints * 8
        
        self.constraint_type_array_offset = align_to(header_size)
        self.constraint_pointer_array_offset = align_to(
            self.constraint_type_array_offset + constraint_type_array_size
        )
        
        current_offset = align_to(
            self.constraint_pointer_array_offset + constraint_pointer_array_size
        )
        
        # ============================================================
        # Calculate offsets for constraint data blocks
        # ============================================================
        
        self.constraint_data_offsets = []
        
        for i, constraint_type in enumerate(constraint_types):
            self.constraint_data_offsets.append(current_offset)
            
            validate_constraint_type_for_writing(constraint_type)
            
            if constraint_type == 0xF:
                current_offset += JCNSConstraintDataTypeFSize
                current_offset = align_to(current_offset)
        
        # ============================================================
        # Build nested data context for each TypeF constraint
        # ============================================================
        
        for i, (constraint_type, cdata) in enumerate(zip(constraint_types, constraint_data_list)):
            if constraint_type == 0xF:
                # Build the context for this TypeF constraint
                nested_context = ConstraintDataFBuildContext(
                    cdata,
                    constraint_index=i,
                    constraint_data_offset=self.constraint_data_offsets[i],
                    current_offset=current_offset,
                    strict_mode=strict_mode
                )
                
                # Update current_offset for next constraint
                current_offset = nested_context.current_offset
                self.nested_data_info[i] = nested_context


def write_jcns_file_v102(stream: BinaryIO, context: JCNSFileV102BuildContext) -> None:
    """
    Write a complete JCNS v1.02 file to a BytesIO stream.
    
    This function writes:
    1. Header (0x30 bytes)
    2. Constraint type array
    3. Constraint data pointer array
    4. Constraint data blocks
    5. Nested data (for each TypeF constraint)
    
    Args:
        stream: BytesIO stream to write to
        context: JCNSFileV102BuildContext instance
    """
    from jcns_header import pack_header
    from jcns_constraint_type_f import (
        write_constraint_data_f,
    )
    from construct import Int64ul
    
    # ============================================================
    # Write header
    # ============================================================
    
    header_offsets = {
        "constraintTypeArrayOffset": context.constraint_type_array_offset,
        "constraintDataPointerArrayOffset": context.constraint_pointer_array_offset,
    }
    header_bytes = pack_header(context.header, header_offsets)
    stream.write(header_bytes)
    
    # ============================================================
    # Write constraint type array
    # ============================================================
    
    stream.write(b'\x00' * (context.constraint_type_array_offset - stream.tell()))
    
    for ctype in context.constraint_types:
        stream.write(bytes([ctype]))
    
    # ============================================================
    # Write constraint data pointer array
    # ============================================================
    
    stream.write(b'\x00' * (context.constraint_pointer_array_offset - stream.tell()))
    
    for offset in context.constraint_data_offsets:
        stream.write(Int64ul.build(offset))
    
    # ============================================================
    # Write constraint data blocks
    # ============================================================
    
    stream.write(b'\x00' * (context.constraint_data_offsets[0] - stream.tell()))
    
    for i, (constraint_type, cdata) in enumerate(zip(context.constraint_types, context.constraint_data_list)):     
        nested_context = context.nested_data_info.get(i)

        if constraint_type == 0xF:
            
            # Seek to the constraint data position and write it
            #type_f_bytes = JCNSConstraintDataTypeF.build(type_f_data)
            #stream.write(type_f_bytes)
            
            # Write nested data
            write_constraint_data_f(stream, nested_context, cdata, context.constraint_data_offsets[i])
