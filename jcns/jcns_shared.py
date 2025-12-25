"""
JCNS shared utilities module.
Contains common functions and helpers used across JCNS modules.
"""

import mmh3
from construct import CString


def CStringUtf16():
    """Create a UTF-16-LE null-terminated string construct"""
    return CString("utf-16-le")


def hash_string(key):
    """
    Hash a string using MMH3 algorithm with JCNS-specific parameters.
    
    Args:
        key: String to hash
        
    Returns:
        32-bit unsigned integer hash value
    """
    key_temp = bytearray()
    for char in key:
        key_temp += char.encode('utf-8')
        key_temp += b'\x00'
    return mmh3.hash_from_buffer(key_temp, seed=0xFFFFFFFF) & 0xFFFFFFFF


def encode_utf16_string(s):
    """Encode string to UTF-16-LE with null terminator"""
    return s.encode('utf-16-le') + b'\x00\x00'


def align_to(offset, alignment=8):
    """
    Align offset to the specified boundary.
    
    Args:
        offset: Current offset
        alignment: Alignment boundary (default 8 bytes)
        
    Returns:
        Aligned offset
    """
    if offset % alignment == 0:
        return offset
    return offset + (alignment - (offset % alignment))
