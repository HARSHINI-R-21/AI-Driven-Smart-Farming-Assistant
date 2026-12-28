import json
from pathlib import Path


class GovernmentSchemeService:
    """Safely exposes only approved government scheme records."""

    PUBLIC_FIELDS = (
        "scheme_id",
        "scheme_name",
        "short_name",
        "government_level",
        "state",
        "ministry",
        "department",
        "category",
        "objective",
        "benefits",
        "eligibility",
        "application_process",
        "official_source_name",
        "official_source_url",
    )

    def __init__(self, data_path=None):
        if data_path is None:
            data_path = (
                Path(__file__).resolve().parent.parent
                / "chunked_data"
                / "government_schemes_standardized_PMKISAN_candidate_repaired.json"
            )

        self.data_path = Path(data_path)
        self.records = []
        self.load_error = None

        try:
            data = json.loads(
                self.data_path.read_text(encoding="utf-8")
            )

            if not isinstance(data, list):
                raise ValueError("Scheme data must be a JSON list.")

            self.records = [
                record for record in data
                if isinstance(record, dict)
            ]

        except (OSError, json.JSONDecodeError, ValueError) as error:
            self.load_error = str(error)

    @property
    def is_ready(self):
        return self.load_error is None

    def get_catalog(self):
        if not self.is_ready:
            raise RuntimeError("Government scheme data is unavailable.")

        approved_schemes = []

        for record in self.records:
            if (
                record.get("verification_status") == "verified"
                and record.get("retrieval_enabled") is True
                and record.get("scheme_id")
                and record.get("scheme_name")
            ):
                approved_schemes.append({
                    field: record[field]
                    for field in self.PUBLIC_FIELDS
                    if field in record
                })

        pending_count = sum(
            1 for record in self.records
            if record.get("verification_status") == "pending_verification"
        )

        if approved_schemes:
            message = "Verified government schemes are available."
            status = "available"
        else:
            message = (
                "Government scheme information is currently under "
                "verification. Please check again later."
            )
            status = "verification_pending"

        return {
            "success": True,
            "status": status,
            "verified_count": len(approved_schemes),
            "pending_count": pending_count,
            "schemes": approved_schemes,
            "message": message,
        }