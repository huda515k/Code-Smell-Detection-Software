"""
External test file for code smell detection.
Simple calculator with some code smells.
"""

import math


class Calculator:
    """A calculator class with intentional code smells."""
    
    def __init__(self):
        self.history = []
        self.memory = 0
    
    def complex_calculation(self, a, b, c, d, e, f, operation_type):  # Large parameter list
        """Perform complex calculations with many parameters."""
        if operation_type == "polynomial":
            # Magic numbers throughout
            result = a * 2.5 + b * 3.14159 + c * 1.618 + d * 0.577 + e * 2.718 + f * 1.414
            
            # Duplicated validation code
            if result > 1000000:  # Magic number
                result = 1000000  # Magic number
            if result < -1000000:  # Magic number  
                result = -1000000  # Magic number
                
            self.history.append(f"Polynomial: {result}")
            return result
            
        elif operation_type == "trigonometric":
            result = math.sin(a) * 0.5 + math.cos(b) * 0.866 + math.tan(c) * 1.732  # Magic numbers
            
            # Duplicated validation code
            if result > 1000000:  # Magic number
                result = 1000000  # Magic number
            if result < -1000000:  # Magic number
                result = -1000000  # Magic number
                
            self.history.append(f"Trigonometric: {result}")
            return result
            
        elif operation_type == "logarithmic":
            result = math.log(abs(a) + 0.001) * 2.302 + math.log10(abs(b) + 0.001) * 1.0  # Magic numbers
            
            # Duplicated validation code  
            if result > 1000000:  # Magic number
                result = 1000000  # Magic number
            if result < -1000000:  # Magic number
                result = -1000000  # Magic number
                
            self.history.append(f"Logarithmic: {result}")
            return result
            
        else:
            return 0
    
    def format_number(self, number_obj):  # Feature envy
        """Format a number using its properties."""
        # This method is more interested in the number object than calculator operations
        if hasattr(number_obj, 'real') and hasattr(number_obj, 'imag'):
            if number_obj.imag != 0:
                return f"{number_obj.real} + {number_obj.imag}i"
            else:
                return str(number_obj.real)
        
        if hasattr(number_obj, '__abs__') and hasattr(number_obj, '__float__'):
            abs_val = number_obj.__abs__()
            if abs_val > 1000000:  # Magic number
                return f"{number_obj.__float__():.2e}"
            else:
                return str(number_obj.__float__())
        
        return str(number_obj)
    
    def basic_math(self, x, y):
        """Basic mathematical operations."""
        results = {}
        results['add'] = x + y
        results['sub'] = x - y  
        results['mul'] = x * y
        
        if y != 0:
            results['div'] = x / y
        else:
            results['div'] = float('inf')
            
        return results


def main():
    calc = Calculator()
    result = calc.complex_calculation(1, 2, 3, 4, 5, 6, "polynomial")
    print(f"Result: {result}")


if __name__ == "__main__":
    main()