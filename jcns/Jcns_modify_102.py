import argparse
from email.policy import default
import json
import ast
import io
from jcns_file import JCNSFileV102BuildContext, write_jcns_file_v102, parse_jcns_file_v102

def remove_field_recursive(obj, field):
    if isinstance(obj, dict):
        obj.pop(field, None)
        for v in obj.values():
            remove_field_recursive(v, field)
    elif isinstance(obj, list):
        for item in obj:
            remove_field_recursive(item, field)

def read_jcns_v102(filename):
    with open(filename, "rb") as f:
        file_data = f.read()
    
    file = parse_jcns_file_v102(io.BytesIO(file_data))
    
    remove_field_recursive(file, "_io")

    print(json.dumps(file, indent=2, default=str, sort_keys=True))

    return file

def write_value(construct, value, array, offset):
    bytes = construct.build(value)
    array[offset:offset + len(bytes)] = bytes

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
        data = read_jcns_v102(args.jcns_file)
        with open(args.json_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
    elif args.command == "pack":
        with open(args.json_file, "r", encoding="utf-8") as f:
            data = json.load(f, object_hook=bytes_object_hook)
        
        # Build file context and write to binary
        file_context = JCNSFileV102BuildContext(
            data["header"],
            data["constraintTypeArray"],
            data["constraintData"],
            strict_mode=True
        )
        
        stream = io.BytesIO()
        write_jcns_file_v102(stream, file_context)
        
        # Write to file
        with open(args.jcns_file, "wb") as f:
            f.write(stream.getvalue())
    else:
        parser.print_help()

if __name__ == "__main__":
    main()