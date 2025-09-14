# Test Plan

## Supported Input Formats
- **text**: English text numbers (e.g., "one", "two", "three", "zero", "nil")
- **binary**: Binary strings (e.g., "101010")
- **octal**: Octal strings (e.g., "52")
- **decimal**: Decimal strings (e.g., "42")
- **hexadecimal**: Hex strings (e.g., "2a")
- **base64**: Base64 encoded strings

## Supported Output Formats
- **text**: English text representation using num2words
- **binary**: Binary string without '0b' prefix
- **octal**: Octal string without '0o' prefix
- **decimal**: Decimal string
- **hexadecimal**: Hex string without '0x' prefix
- **base64**: Base64 encoded string

## Expected Errors
- **ValueError**: Invalid input formats, conversion failures, invalid input/output types
- **TypeError**: Invalid data types passed to conversion functions

## Edge Cases
- Empty input strings
- Invalid characters in numeric strings
- Negative integers (may not be supported in all formats)
- Overflow bounds
- Malformed base64 strings

## Endianness
- **CRITICAL BUG**: base64 integers currently use big-endian byte order, but must use little-endian as per requirements

## Test Coverage Requirements
- All supported input types -> all supported output types (matrix coverage)
- Error handling for invalid inputs
- Base64 little-endian vs big-endian behavior validation
- Roundtrip conversion validation
