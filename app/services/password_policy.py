"""
Password Policy Service - Validates password strength and enforces security rules
"""
import re

class PasswordPolicy:
    """
    Password policy enforcement service
    Validates passwords against security requirements
    """
    
    # Policy Configuration
    MIN_LENGTH = 8
    MAX_LENGTH = 128
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_DIGIT = True
    REQUIRE_SPECIAL = True
    SPECIAL_CHARACTERS = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    @classmethod
    def validate(cls, password):
        """
        Validate password against policy
        
        Args:
            password: Password string to validate
            
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
        """
        if not password:
            return False, "Password is required"
        
        # Check length
        if len(password) < cls.MIN_LENGTH:
            return False, f"Password must be at least {cls.MIN_LENGTH} characters long"
        
        if len(password) > cls.MAX_LENGTH:
            return False, f"Password must not exceed {cls.MAX_LENGTH} characters"
        
        # Check uppercase
        if cls.REQUIRE_UPPERCASE and not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        # Check lowercase
        if cls.REQUIRE_LOWERCASE and not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        # Check digit
        if cls.REQUIRE_DIGIT and not re.search(r'\d', password):
            return False, "Password must contain at least one digit"
        
        # Check special character
        if cls.REQUIRE_SPECIAL:
            if not any(char in cls.SPECIAL_CHARACTERS for char in password):
                return False, f"Password must contain at least one special character ({cls.SPECIAL_CHARACTERS[:10]}...)"
        
        return True, None
    
    @classmethod
    def check_strength(cls, password):
        """
        Calculate password strength score (0-100)
        
        Args:
            password: Password string to check
            
        Returns:
            int: Strength score 0-100
        """
        if not password:
            return 0
        
        score = 0
        
        # Length score (max 30 points)
        length = len(password)
        if length >= cls.MIN_LENGTH:
            score += min(30, (length - cls.MIN_LENGTH) * 3 + 10)
        
        # Character variety (max 40 points)
        has_lower = bool(re.search(r'[a-z]', password))
        has_upper = bool(re.search(r'[A-Z]', password))
        has_digit = bool(re.search(r'\d', password))
        has_special = any(char in cls.SPECIAL_CHARACTERS for char in password)
        
        variety_count = sum([has_lower, has_upper, has_digit, has_special])
        score += variety_count * 10
        
        # Complexity bonus (max 30 points)
        # Check for patterns
        has_consecutive = bool(re.search(r'(.)\1{2,}', password))  # aaa, 111, etc.
        has_sequential = cls._has_sequential(password)  # abc, 123, etc.
        
        if not has_consecutive:
            score += 10
        if not has_sequential:
            score += 10
        
        # Length bonus
        if length >= 12:
            score += 5
        if length >= 16:
            score += 5
        
        return min(100, score)
    
    @staticmethod
    def _has_sequential(password):
        """Check for sequential characters (abc, 123, etc.)"""
        sequences = [
            'abcdefghijklmnopqrstuvwxyz',
            '0123456789',
            'qwertyuiop',
            'asdfghjkl',
            'zxcvbnm'
        ]
        
        password_lower = password.lower()
        for seq in sequences:
            for i in range(len(seq) - 2):
                if seq[i:i+3] in password_lower or seq[i:i+3][::-1] in password_lower:
                    return True
        return False
    
    @classmethod
    def get_strength_label(cls, score):
        """
        Get human-readable strength label
        
        Args:
            score: Strength score 0-100
            
        Returns:
            str: Strength label
        """
        if score < 30:
            return "Weak"
        elif score < 60:
            return "Fair"
        elif score < 80:
            return "Good"
        else:
            return "Strong"
    
    @classmethod
    def get_requirements(cls):
        """
        Get list of password requirements
        
        Returns:
            list: List of requirement strings
        """
        requirements = [
            f"At least {cls.MIN_LENGTH} characters long"
        ]
        
        if cls.REQUIRE_UPPERCASE:
            requirements.append("At least one uppercase letter (A-Z)")
        
        if cls.REQUIRE_LOWERCASE:
            requirements.append("At least one lowercase letter (a-z)")
        
        if cls.REQUIRE_DIGIT:
            requirements.append("At least one digit (0-9)")
        
        if cls.REQUIRE_SPECIAL:
            requirements.append(f"At least one special character ({cls.SPECIAL_CHARACTERS[:15]}...)")
        
        return requirements
