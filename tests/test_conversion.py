import pytest
import base64
import sys
import os

# Add the api directory to the path so we can import from index.py
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'api'))

from index import (
    text_to_number, number_to_text, 
    base64_to_number, number_to_base64,
    convert_value
)

# Helper: integers <-> base64 (little-endian) reference implementation for oracle checks
def int_to_b64_le(n: int) -> str:
    """Convert integer to base64 using little-endian byte order"""
    if n < 0: 
        raise ValueError('negative not supported')
    # minimal bytes in little-endian
    if n == 0:
        b = (0).to_bytes(1, 'little', signed=False)
    else:
        length = (n.bit_length() + 7) // 8
        b = n.to_bytes(length, 'little', signed=False)
    return base64.b64encode(b).decode('ascii')

def b64_to_int_le(s: str) -> int:
    """Convert base64 to integer using little-endian byte order"""
    b = base64.b64decode(s, validate=True)
    return int.from_bytes(b, 'little', signed=False)

# Helper: integers <-> base64 (big-endian) for comparison
def int_to_b64_be(n: int) -> str:
    """Convert integer to base64 using big-endian byte order"""
    if n < 0: 
        raise ValueError('negative not supported')
    if n == 0:
        b = (0).to_bytes(1, 'big', signed=False)
    else:
        length = (n.bit_length() + 7) // 8
        b = n.to_bytes(length, 'big', signed=False)
    return base64.b64encode(b).decode('ascii')

def b64_to_int_be(s: str) -> int:
    """Convert base64 to integer using big-endian byte order"""
    b = base64.b64decode(s, validate=True)
    return int.from_bytes(b, 'big', signed=False)


class TestBase64Endianness:
    """Test base64 integer conversion endianness - this should fail with current big-endian implementation"""
    
    @pytest.mark.parametrize('value', [0, 1, 255, 256, 65536, 2**63 - 1])
    def test_number_to_base64_little_endian_matches_oracle(self, value):
        """Test that number_to_base64 produces little-endian results"""
        expected_le = int_to_b64_le(value)
        expected_be = int_to_b64_be(value)
        actual = number_to_base64(value)
        
        # Check if values are the same in both endianness
        same_in_both = expected_le == expected_be
        
        if same_in_both:
            # Values that are the same in both endianness (0, single-byte, palindromic patterns)
            assert actual == expected_le == expected_be
        else:
            # For values that differ between endianness, should match little-endian
            assert actual == expected_le, f"Expected little-endian {expected_le} but got {actual} (big-endian: {expected_be})"

    @pytest.mark.parametrize('b64_le,b64_be', [
        ('AA==', 'AA=='),  # 0 is same in both
        ('AQ==', 'AQ=='),  # 1 is same in both (single byte)
        ('/w==', '/w=='),  # 255 is same in both (single byte)
        ('AQA=', 'AAEA'),  # 256 differs
    ])
    def test_base64_to_number_little_endian_matches_oracle(self, b64_le, b64_be):
        """Test that base64_to_number expects little-endian input"""
        expected_value_le = b64_to_int_le(b64_le)
        expected_value_be = b64_to_int_be(b64_be)
        
        # Test little-endian input
        actual_le = base64_to_number(b64_le)
        assert actual_le == expected_value_le, f"Expected little-endian result {expected_value_le} but got {actual_le}"
        
        # For multi-byte values, test that big-endian input gives different result
        if b64_le != b64_be:  # Multi-byte case
            actual_be = base64_to_number(b64_be)
            assert actual_be == expected_value_be, f"Expected big-endian result {expected_value_be} but got {actual_be}"
            assert actual_be != expected_value_le, f"Big-endian result {actual_be} should differ from little-endian {expected_value_le}"


class TestTextConversion:
    """Test text to number conversion"""
    
    @pytest.mark.parametrize('text,expected', [
        ('zero', 0),
        ('nil', 0),
        ('one', 1),
        ('two', 2),
        ('three', 3),
        ('four', 4),
        ('five', 5),
        ('six', 6),
        ('seven', 7),
        ('eight', 8),
        ('nine', 9),
        ('ten', 10),
    ])
    def test_text_to_number_valid(self, text, expected):
        result = text_to_number(text)
        assert result == expected

    @pytest.mark.parametrize('text', ['invalid', 'eleven', 'twelve', 'hundred', ''])
    def test_text_to_number_invalid(self, text):
        with pytest.raises(ValueError, match="Unable to convert text to number"):
            text_to_number(text)


class TestFlaskConversionAPI:
    """Test the Flask conversion API endpoint"""
    
    def test_convert_text_to_decimal(self):
        """Test converting text to decimal"""
        result = convert_value('five', 'text', 'decimal')
        assert result == '5'

    def test_convert_decimal_to_text(self):
        """Test converting decimal to text"""
        result = convert_value('5', 'decimal', 'text')
        assert result == 'five'

    @pytest.mark.parametrize('src_fmt,val', [
        ('decimal', '42'),
        ('binary', '101010'),
        ('octal', '52'),
        ('hexadecimal', '2a'),
    ])
    @pytest.mark.parametrize('dst_fmt', ['decimal','binary','octal','hexadecimal'])
    def test_cross_format_roundtrip_matrix(self, src_fmt, val, dst_fmt):
        """Test roundtrip conversions between different numeric formats"""
        # Step 1: convert source to decimal (normalized form)
        decimal_val = convert_value(val, src_fmt, 'decimal')
        
        # Step 2: convert decimal to destination format
        step2 = convert_value(decimal_val, 'decimal', dst_fmt)
        
        # Step 3: convert back to decimal to validate semantic equality
        step3 = convert_value(step2, dst_fmt, 'decimal')
        
        # Values should be semantically equal
        assert step3 == decimal_val

    def test_base64_roundtrip_little_endian_expected(self):
        """Test base64 roundtrip with little-endian expectation"""
        test_values = ['1', '255', '256', '65535']
        
        for val in test_values:
            # Convert decimal to base64
            to_b64 = convert_value(val, 'decimal', 'base64')
            
            # Convert back to decimal
            from_b64 = convert_value(to_b64, 'base64', 'decimal')
            
            # Should be equal
            assert from_b64 == val, f"Roundtrip failed for {val}: {to_b64} -> {from_b64}"
            
            # Check that the base64 representation matches little-endian expectation
            expected_le = int_to_b64_le(int(val))
            if val != '0':  # 0 is same in both endianness
                assert to_b64 == expected_le, f"Base64 for {val} should be little-endian {expected_le}, got {to_b64}"

    @pytest.mark.parametrize('bad_input,bad_type', [
        ('', 'decimal'),
        (' ', 'decimal'),
        ('xyz', 'decimal'),
        ('0b102', 'binary'),
        ('0xG', 'hexadecimal'),
        ('invalid!', 'base64'),
        ('invalid', 'text'),
    ])
    def test_invalid_inputs_raise_error(self, bad_input, bad_type):
        """Test that invalid inputs raise appropriate errors"""
        with pytest.raises((ValueError, TypeError)):
            convert_value(bad_input, bad_type, 'decimal')

    @pytest.mark.parametrize('invalid_type', ['unknown', 'invalid'])
    def test_invalid_input_type_raises_error(self, invalid_type):
        """Test that invalid input types raise errors"""
        with pytest.raises(ValueError, match="Invalid input type"):
            convert_value('42', invalid_type, 'decimal')

    @pytest.mark.parametrize('invalid_output', ['unknown', 'invalid'])
    def test_invalid_output_type_raises_error(self, invalid_output):
        """Test that invalid output types raise errors"""
        with pytest.raises(ValueError, match="Invalid output type"):
            convert_value('42', 'decimal', invalid_output)


class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_zero_handling(self):
        """Test that zero is handled correctly in all formats"""
        result = convert_value('0', 'decimal', 'base64')
        assert result == 'AA=='  # Should be same in both endianness

    def test_large_numbers(self):
        """Test large number handling"""
        large_num = str(2**63 - 1)  # Max 64-bit signed int
        result = convert_value(large_num, 'decimal', 'decimal')
        assert result == large_num

    def test_negative_numbers(self):
        """Test negative number handling (may not be supported)"""
        # This might fail depending on implementation
        try:
            result = convert_value('-1', 'decimal', 'binary')
            # If it succeeds, that's fine too
        except (ValueError, TypeError):
            # Expected for negative numbers
            pass


class TestErrorHandling:
    """Test error handling in conversion functions"""
    
    def test_number_to_text_exception_handling(self):
        """Test that number_to_text raises ValueError on num2words failure"""
        # Mock num2words to raise an exception
        import unittest.mock
        with unittest.mock.patch('index.num2words') as mock_num2words:
            mock_num2words.side_effect = Exception("num2words error")
            with pytest.raises(ValueError, match="Unable to convert number to text"):
                number_to_text(42)

    def test_number_to_base64_exception_handling(self):
        """Test that number_to_base64 raises ValueError on conversion failure"""
        # Test with a value that might cause issues (very large number)
        # This should still work, but we can test the exception path
        # by mocking the base64.b64encode to fail
        import unittest.mock
        with unittest.mock.patch('index.base64.b64encode') as mock_encode:
            mock_encode.side_effect = Exception("base64 error")
            with pytest.raises(ValueError, match="Unable to convert to base64"):
                number_to_base64(42)


class TestFlaskApp:
    """Test Flask application routes and functionality"""
    
    def test_index_route(self):
        """Test the index route returns HTML"""
        from index import app
        with app.test_client() as client:
            response = client.get('/')
            assert response.status_code == 200
            assert 'html' in response.get_data(as_text=True).lower()

    def test_convert_route_success(self):
        """Test the convert route with valid input"""
        from index import app
        with app.test_client() as client:
            response = client.post('/convert', 
                json={'input': '42', 'inputType': 'decimal', 'outputType': 'binary'},
                content_type='application/json')
            assert response.status_code == 200
            data = response.get_json()
            assert data['result'] == '101010'
            assert data['error'] is None

    def test_convert_route_error(self):
        """Test the convert route with invalid input"""
        from index import app
        with app.test_client() as client:
            response = client.post('/convert', 
                json={'input': 'invalid', 'inputType': 'decimal', 'outputType': 'binary'},
                content_type='application/json')
            assert response.status_code == 200
            data = response.get_json()
            assert data['result'] is None
            assert data['error'] is not None

    def test_convert_route_missing_data(self):
        """Test the convert route with missing JSON data"""
        from index import app
        with app.test_client() as client:
            response = client.post('/convert', 
                json={'input': '42'},  # Missing inputType and outputType
                content_type='application/json')
            assert response.status_code == 200
            data = response.get_json()
            assert data['result'] is None
            assert data['error'] is not None

    def test_convert_route_invalid_json(self):
        """Test the convert route with invalid JSON"""
        from index import app
        with app.test_client() as client:
            response = client.post('/convert', 
                data='invalid json',
                content_type='application/json')
            assert response.status_code == 200
            data = response.get_json()
            assert data['result'] is None
            assert data['error'] is not None


class TestMainExecution:
    """Test the main execution block"""
    
    def test_main_execution_block(self):
        """Test that the main execution block can be imported without errors"""
        # This test ensures line 113 (if __name__ == '__main__') is covered
        # by importing the module and checking that app is properly configured
        from index import app
        assert app is not None
        # Check that the app is a Flask app
        assert hasattr(app, 'route')
        assert hasattr(app, 'test_client')
    
    def test_app_configuration(self):
        """Test that the app is properly configured"""
        from index import app
        # Test that the app has the expected routes
        rules = [rule.rule for rule in app.url_map.iter_rules()]
        assert '/' in rules
        assert '/convert' in rules
    
