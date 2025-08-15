# report_writer.py
# 1. ReportWriter - creates a professional research report from the synthesis

from datetime import datetime

class ReportWriter:
    def __init__(self, author="DeepResearchAgent"):
        self.author = author

    async def write(self, synthesis, user_context):
        """
        Build a text report. In production, support multiple formats (pdf, md).
        """
        header = (
            f"Research Report\n"
            f"Topic: {user_context.current_query}\n"
            f"Author: {self.author}\n"
            f"Generated: {datetime.utcnow().isoformat()}Z\n"
            "===\n\n"
        )

        if not synthesis or not synthesis.get("findings"):
            body = "No substantial findings were discovered.\n"
        else:
            body = f"Summary:\n{synthesis.get('summary','')}\n\n"
            body += "Key Findings:\n"
            for n, f in enumerate(synthesis["findings"], start=1):
                body += f"{n}. {f.get('title')}\n   URL: {f.get('url')}\n   Excerpt: {f.get('excerpt')[:300]}\n\n"
            body += f"Confidence: {synthesis.get('confidence')}\n\n"

        footer = "=== End of Report ===\n"
        return header + body + footer
