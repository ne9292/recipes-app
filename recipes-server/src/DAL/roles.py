from enum import Enum


class Role(str, Enum):
    """ תפקידי משתמש. הערך נשמר במסד תמיד באותיות קטנות. """
    ADMIN = 'admin'
    UPLOADER = 'uploader'
    READER = 'reader'
