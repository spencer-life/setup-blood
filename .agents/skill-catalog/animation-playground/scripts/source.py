"""Read Animation Playground source without running it or overwriting a file."""

import argparse
import hashlib
import json
import re
import sys
from urllib.request import urlopen

SITE = "https://animation-playground.ketamized.chatgpt.site"


def unwrap(value):
    """Accept a payload, an MCP result object or a JSON text block."""
    if isinstance(value, dict):
        value = value.get("result", value)
        value = value.get("structuredContent") or value.get("content") or value
    if isinstance(value, list):
        value = next((item for item in value if item.get("type") == "text"), {})
    if isinstance(value, dict) and value.get("type") == "text":
        value = value["text"]
    return json.loads(value) if isinstance(value, str) else value


def assemble(records, name, fmt):
    parts, offset, checksum = [], 0, None
    for item in records if isinstance(records, list) else [records]:
        chunk = unwrap(item)
        if offset is None or (chunk["id"], chunk["format"], chunk["offset"]) != (
            name,
            fmt,
            offset,
        ):
            raise ValueError("Wrong component, format or chunk order")
        if checksum is not None and chunk["sha256"] != checksum:
            raise ValueError("Source revision changed during retrieval")
        checksum = chunk["sha256"]
        text = chunk["source"]
        if not isinstance(text, str) or not text:
            raise ValueError("Missing chunk source")
        parts.append(text)
        # Plugin offsets count JavaScript UTF-16 code units.
        end = offset + len(text.encode("utf-16-le")) // 2
        offset = chunk["nextOffset"]
        if offset is not None and offset != end:
            raise ValueError("Inconsistent continuation offset")
    if offset is not None or not checksum:
        raise ValueError("Incomplete plugin response")
    return "".join(parts), checksum


def download(name, fmt):
    with urlopen(f"{SITE}/ai/{name}.json", timeout=20) as response:
        if response.url != f"{SITE}/ai/{name}.json":
            raise ValueError("Unexpected redirect")
        record = json.load(response)
    if record["id"] != name:
        raise ValueError("Wrong component")
    return record["standaloneHTML"] if fmt == "html" else record["react"][fmt]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id")
    parser.add_argument("format", choices=("tsx", "jsx", "html"))
    parser.add_argument(
        "--chunks", action="store_true", help="Read plugin JSON on stdin"
    )
    parser.add_argument("--sha256", help="Expected full source checksum")
    parser.add_argument("--out", help="Write to a new file instead of stdout")
    args = parser.parse_args()
    if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", args.id):
        parser.error("Expected a catalog ID")
    checksum = None
    if args.chunks:
        source, checksum = assemble(json.load(sys.stdin.buffer), args.id, args.format)
    else:
        source = download(args.id, args.format)
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Empty source")
    data = source.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    for expected in (checksum, args.sha256):
        if expected is not None and digest != expected.lower():
            raise ValueError("Source SHA-256 mismatch")
    if args.out:
        with open(args.out, "xb") as output:
            output.write(data)
    else:
        sys.stdout.buffer.write(data)
    print(f"{digest}  {args.id}.{args.format} ({len(data)} bytes)", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as exc:
        sys.exit(f"Source retrieval failed: {exc}")
