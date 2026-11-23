import re
from typing import List, Tuple
from models import CitationItem


def verify_citations(citations: List[CitationItem], retrieved_texts: List[str]) -> Tuple[bool, List[CitationItem], List[str]]:
    """
    Validates that each cited section or rule legitimately appears in the retrieved reference context.
    Prevents hallucination of non-existent section numbers.
    """
    valid_citations: List[CitationItem] = []
    dropped_citations: List[str] = []

    combined_reference = " ".join(retrieved_texts).lower()

    for item in citations:
        # Normalize the rule/section identifier for matching
        identifier = item.section_or_rule.lower().strip()
        tokens = re.findall(r'[a-zA-Z0-9]+', identifier)

        # Check if key numbers and terms appear in the retrieved context
        matches = all(token in combined_reference for token in tokens if len(token) > 1)

        if matches:
            valid_citations.append(item)
        else:
            dropped_citations.append(item.section_or_rule)

    passed = len(dropped_citations) == 0 and len(valid_citations) > 0
    return passed, valid_citations, dropped_citations
