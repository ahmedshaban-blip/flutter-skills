import unittest

from csvmd.table import EmptyInputError, build_table, compute_alignments


class BuildTable(unittest.TestCase):
    def test_header_and_rows(self):
        table = build_table("a,b\n1,2\n3,4\n")
        self.assertEqual(table.header, ["a", "b"])
        self.assertEqual(table.rows, [["1", "2"], ["3", "4"]])
        self.assertEqual(table.widths, [])

    def test_quoted_comma_stays_one_cell(self):
        table = build_table('a,b\n"one, two",3\n')
        self.assertEqual(table.rows, [["one, two", "3"]])

    def test_bom_is_stripped(self):
        table = build_table("\ufeffname,age\nada,36\n")
        self.assertEqual(table.header, ["name", "age"])

    def test_header_only(self):
        table = build_table("a,b\n")
        self.assertEqual(table.rows, [])

    def test_narrow_row_is_padded_and_reported(self):
        table = build_table("a,b,c\n1,2\n")
        self.assertEqual(table.rows, [["1", "2", ""]])
        self.assertEqual(len(table.widths), 1)
        self.assertEqual(table.widths[0].kind, "narrow")
        self.assertEqual(table.widths[0].line, 2)

    def test_wide_row_is_truncated_and_reported(self):
        table = build_table("a,b\n1,2,3\n")
        self.assertEqual(table.rows, [["1", "2"]])
        self.assertEqual(table.widths[0].kind, "wide")

    def test_empty_input_raises(self):
        with self.assertRaises(EmptyInputError):
            build_table("")

    def test_crlf_is_parsed(self):
        table = build_table("a,b\r\n1,2\r\n")
        self.assertEqual(table.rows, [["1", "2"]])


class Alignments(unittest.TestCase):
    def test_numeric_column_is_right(self):
        table = build_table("name,age\nada,36\nbob,7\n")
        self.assertEqual(compute_alignments(table), ["left", "right"])

    def test_text_column_is_left(self):
        table = build_table("name,age\nada,old\n")
        self.assertEqual(compute_alignments(table), ["left", "left"])

    def test_all_empty_column_is_left(self):
        table = build_table("a,b\n,2\n,3\n")
        self.assertEqual(compute_alignments(table), ["left", "right"])

    def test_exponent_counts_as_a_number(self):
        table = build_table("v\n1e5\n")
        self.assertEqual(compute_alignments(table), ["right"])


if __name__ == "__main__":
    unittest.main()
