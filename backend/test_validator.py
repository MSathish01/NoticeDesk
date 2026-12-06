import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from models import CitationItem
from validator import verify_citations
from main import mask_pii


class TestNoticeDeskGuardrails(unittest.TestCase):
    def test_valid_citation_passes(self):
        cit = CitationItem(
            act="CGST Rules 2017",
            section_or_rule="Rule 88D",
            url="https://tutorial.gst.gov.in/userguide/returns/Manual_Return_Compliance_ITC.htm",
            quoted_passage="Excess ITC between GSTR-2B and GSTR-3B."
        )
        retrieved = ["Rule 88D: Manner of dealing with difference in input tax credit between GSTR-2B and GSTR-3B."]
        passed, valid, dropped = verify_citations([cit], retrieved)
        self.assertTrue(passed)
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(dropped), 0)

    def test_hallucinated_section_is_rejected(self):
        cit = CitationItem(
            act="CGST Rules 2017",
            section_or_rule="Section 999Z",
            url="https://cbic-gst.gov.in",
            quoted_passage="Fabricated penalty clause."
        )
        retrieved = ["Rule 88C: Manner of dealing with difference in liability reported in GSTR-1 and GSTR-3B."]
        passed, valid, dropped = verify_citations([cit], retrieved)
        self.assertFalse(passed)
        self.assertEqual(len(valid), 0)
        self.assertIn("Section 999Z", dropped)

    def test_pii_masking_gstin_and_pan(self):
        sample = "Notice for GSTIN 33AABCU9603R1ZM and PAN AABCU9603R issued today."
        masked = mask_pii(sample)
        self.assertNotIn("33AABCU9603R1ZM", masked)
        self.assertNotIn("AABCU9603R", masked)
        self.assertIn("[MASKED_GSTIN]", masked)
        self.assertIn("[MASKED_PAN]", masked)


if __name__ == "__main__":
    unittest.main()
