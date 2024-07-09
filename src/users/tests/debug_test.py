import unittest


class TestDebug(unittest.TestCase):

    def test_debug(self):
        assert "hello".upper() == "HELLO"
