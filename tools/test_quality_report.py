#!/usr/bin/env python3
"""Synthetic tests for the evidence parser; no Android runtime required."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from quality_report import summarize


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, name="TEST-example.xml", body="", **overrides):
        attrs = dict(tests="1", failures="0", errors="0", skipped="0")
        attrs.update(overrides)
        root = ET.Element("testsuite", attrs)
        case = ET.SubElement(root, "testcase", classname="Example", name="test")
        if body:
            ET.SubElement(case, body)
        ET.ElementTree(root).write(self.root / name)

    def test_pass(self):
        self.write()
        self.assertEqual(summarize(self.root, 1)["tests"], 1)

    def test_missing(self):
        with self.assertRaises(ValueError):
            summarize(self.root, 1)

    def test_failed(self):
        self.write(body="failure", failures="1")
        with self.assertRaises(ValueError):
            summarize(self.root, 1)

    def test_skipped(self):
        self.write(body="skipped", skipped="1")
        with self.assertRaises(ValueError):
            summarize(self.root, 1)

    def test_error(self):
        self.write(body="error", errors="1")
        with self.assertRaises(ValueError):
            summarize(self.root, 1)

    def test_mismatch(self):
        self.write(tests="2")
        with self.assertRaises(ValueError):
            summarize(self.root, 1)

    def test_duplicate(self):
        self.write()
        self.write(name="TEST-duplicate.xml")
        with self.assertRaises(ValueError):
            summarize(self.root, 1)

    def test_below_baseline(self):
        self.write()
        with self.assertRaises(ValueError):
            summarize(self.root, 2)

    def test_malformed_xml(self):
        (self.root / "TEST-bad.xml").write_text("<testsuite>")
        with self.assertRaises(ET.ParseError):
            summarize(self.root, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
