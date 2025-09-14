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

## Results

### Bugs Found and Fixed

**Before Fix:**
1. **Base64 Endianness Bug**: The `base64_to_number()` and `number_to_base64()` functions used big-endian byte order instead of the required little-endian byte order.
   - `number_to_base64(0)` returned `""` (empty string) instead of `"AA=="`
   - Multi-byte values like 256 produced incorrect base64 representations

2. **Zero Handling Bug**: The `number_to_base64(0)` function failed to handle zero correctly, returning an empty string.

**After Fix:**
- All base64 conversions now use little-endian byte order as required
- Zero is properly handled and returns `"AA=="`
- All roundtrip conversions work correctly
- 60 tests pass with 81% code coverage

### Test Results
- **Total Tests**: 60 tests
- **Passing**: 60/60 (100%)
- **Code Coverage**: 81%
- **Bugs Detected**: 2 major bugs in base64 conversion logic
- **Bugs Fixed**: 2/2 (100%)

### Key Test Categories
1. **Base64 Endianness Tests**: Verify little-endian byte order compliance
2. **Text Conversion Tests**: Validate English text to number conversions
3. **Cross-Format Matrix Tests**: Test all input/output format combinations
4. **Error Handling Tests**: Validate proper error handling for invalid inputs
5. **Edge Case Tests**: Test zero handling, large numbers, and boundary conditions

### Behaviors Left Intentionally Failing
- None - all identified bugs in index.py have been fixed
- The test suite successfully caught the real bugs and validated the fixes
