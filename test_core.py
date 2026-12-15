import unittest

from uscc_validator import UsccError, check_char, normalize, parse, validate

# Codes generated from the algorithm itself for the structural tests, plus one
# real registration entry to prove the implementation matches the live registry.
REAL_CODE = "91330100716105852F"   # Alibaba (China) Co., Ltd. — Hangzhou, Zhejiang


class TestCheckChar(unittest.TestCase):
    def test_reproduces_real_code(self):
        self.assertEqual(check_char(REAL_CODE[:17]), REAL_CODE[17])

    def test_requires_17(self):
        with self.assertRaises(UsccError):
            check_char("9133010071610585")  # 16 characters

    def test_rejects_ambiguous_letters(self):
        for bad in ("I", "O", "S", "V", "Z"):
            with self.assertRaises(UsccError):
                check_char("9133010071610585" + bad)


class TestValidate(unittest.TestCase):
    def test_real_code_passes(self):
        self.assertTrue(validate(REAL_CODE))

    def test_lowercase_and_spacing_are_forgiven(self):
        self.assertTrue(validate(" 91330100716105852f "))

    def test_single_wrong_character_fails(self):
        broken = REAL_CODE[:17] + ("0" if REAL_CODE[17] != "0" else "1")
        self.assertFalse(validate(broken))

    def test_wrong_length_fails(self):
        self.assertFalse(validate(REAL_CODE[:17]))
        self.assertFalse(validate(REAL_CODE + "0"))

    def test_garbage_does_not_raise(self):
        for junk in ("", "hello", "ABCDEFGHIJKLMNOPQR", None, 12345):
            self.assertFalse(validate(junk))


class TestParse(unittest.TestCase):
    def test_parts_of_real_code(self):
        info = parse(REAL_CODE)
        self.assertTrue(info.check_char_valid)
        self.assertEqual(info.entity_type_code, "91")
        self.assertEqual(info.entity_type, "Enterprise (企业)")
        self.assertEqual(info.region_code, "330100")
        self.assertEqual(info.province, "Zhejiang")

    def test_strict_mode_rejects_bad_check_char(self):
        broken = REAL_CODE[:17] + ("0" if REAL_CODE[17] != "0" else "1")
        with self.assertRaises(UsccError):
            parse(broken, strict=True)
        self.assertFalse(parse(broken).check_char_valid)

    def test_solo_trader_code(self):
        prefix = "92330100716105852"  # 17 characters, sole-trader authority+type
        code = prefix + check_char(prefix)
        info = parse(code)
        self.assertEqual(info.entity_type, "Individual business / sole trader (个体工商户)")


class TestNormalize(unittest.TestCase):
    def test_strips_pasted_noise(self):
        self.assertEqual(normalize(" 9133-0100 7161（05852）f "), "91330100716105852F")


if __name__ == "__main__":
    unittest.main()
