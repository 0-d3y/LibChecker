import unittest

from main import DEFAULT_LIBRARIES, audit_packages, build_parser


class TestLibChecker(unittest.TestCase):
    def test_default_libraries_are_unique(self) -> None:
        lowered = [pkg.lower() for pkg in DEFAULT_LIBRARIES]
        self.assertEqual(len(lowered), len(set(lowered)))

    def test_audit_packages_deduplicates_and_reports_missing(self) -> None:
        report = audit_packages(["nonexistent-pkg-s4tech-xyz", "nonexistent-pkg-s4tech-xyz"])
        self.assertEqual(len(report), 1)
        self.assertFalse(report[0]["installed"])
        self.assertIsNone(report[0]["version"])

    def test_cli_parser_defaults(self) -> None:
        args = build_parser().parse_args(["--json", "--no-banner", "-p", "requests", "pytest"])
        self.assertTrue(args.json)
        self.assertTrue(args.no_banner)
        self.assertFalse(args.install)
        self.assertEqual(args.packages, ["requests", "pytest"])


if __name__ == "__main__":
    unittest.main()
