from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SearchCriteria:
    industry: str
    company_size: str       # e.g. "10-50", "51-200", "201-1000", "1000+"
    target_role: str        # e.g. "VP of Marketing", "CTO", "Head of Sales"
    geography: str          # e.g. "United States", "Europe", "Global"
    pain_points: list[str] = field(default_factory=list)
    product_description: str = ""


@dataclass
class Lead:
    name: str
    title: str
    company: str
    industry: str
    company_size: str
    location: str
    linkedin_url: Optional[str] = None
    email_guess: Optional[str] = None
    qualification_score: int = 0        # 0-100
    qualification_reason: str = ""
    outreach_subject: str = ""
    outreach_body: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "title": self.title,
            "company": self.company,
            "industry": self.industry,
            "company_size": self.company_size,
            "location": self.location,
            "linkedin_url": self.linkedin_url,
            "email_guess": self.email_guess,
            "qualification_score": self.qualification_score,
            "qualification_reason": self.qualification_reason,
            "outreach_subject": self.outreach_subject,
            "outreach_body": self.outreach_body,
        }
