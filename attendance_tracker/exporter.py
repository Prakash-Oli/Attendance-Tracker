"""CSV and zero-dependency PDF 1.4 report exporters."""

from __future__ import annotations

import csv
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Iterable

from .models import AnalyticsSummary, AttendanceRecord, SubjectStat


def export_attendance_csv(
    file_path: str | Path,
    records: Iterable[AttendanceRecord],
) -> int:
    """Write attendance records to a UTF-8 CSV file and return row count."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(records)

    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Date", "Subject", "Roll No", "Student Name", "Status", "Notes"])
        for rec in rows:
            writer.writerow([rec.date, rec.subject, rec.roll_no, rec.student_name, rec.status, rec.notes])

    return len(rows)


def _escape_pdf_text(text: str) -> str:
    ascii_safe = text.encode("latin-1", errors="replace").decode("latin-1")
    return (
        ascii_safe.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )


def _build_pdf_bytes(page_streams: list[bytes]) -> bytes:
    """Assemble a valid multi-page PDF 1.4 binary using Helvetica and Courier Type1 fonts."""
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    # Object 1: Catalog, Object 2: Pages (populated after page creation)
    add_obj(b"<< /Type /Catalog /Pages 2 0 R >>")
    add_obj(b"")  # placeholder for /Pages
    font_regular_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    font_mono_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>")

    page_ids: list[int] = []
    for stream_data in page_streams:
        content_id = add_obj(
            f"<< /Length {len(stream_data)} >>\nstream\n".encode("ascii")
            + stream_data
            + b"\nendstream"
        )
        page_id = add_obj(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 {font_regular_id} 0 R /F2 {font_bold_id} 0 R /F3 {font_mono_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")

    chunks = [b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"]
    offsets = [0]

    for idx, obj_body in enumerate(objects, start=1):
        offsets.append(sum(len(c) for c in chunks))
        chunks.append(f"{idx} 0 obj\n".encode("ascii"))
        chunks.append(obj_body)
        chunks.append(b"\nendobj\n")

    xref_offset = sum(len(c) for c in chunks)
    chunks.append(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    chunks.append(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        chunks.append(f"{off:010d} 00000 n \n".encode("ascii"))

    chunks.append(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return b"".join(chunks)


def export_attendance_pdf(
    file_path: str | Path,
    records: Iterable[AttendanceRecord],
    *,
    title: str = "Attendance Tracker Report",
    analytics: AnalyticsSummary | None = None,
    subject_breakdown: Iterable[SubjectStat] | None = None,
) -> int:
    """Export attendance records into a clean, multi-page PDF 1.4 report."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(records)

    rows_per_page = 38
    pages_rows = [
        rows[i : i + rows_per_page]
        for i in range(0, max(1, len(rows)), rows_per_page)
    ]
    total_pages = len(pages_rows)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    page_streams: list[bytes] = []
    for page_idx, chunk in enumerate(pages_rows, start=1):
        lines: list[str] = []

        # Header bar
        lines.append("0.118 0.251 0.686 rg")
        lines.append("36 720 540 42 re f")
        lines.append("1 1 1 rg")
        lines.append(f"BT /F2 15 Tf 48 742 Td ({_escape_pdf_text(title)}) Tj ET")
        lines.append(
            f"BT /F1 9 Tf 48 727 Td (Generated: {_escape_pdf_text(generated_at)}   |   Records: {len(rows)}) Tj ET"
        )

        # Summary strip on first page
        y_cursor = 696
        if page_idx == 1 and analytics is not None:
            summary_line = (
                f"Students: {analytics.total_students}   "
                f"Sessions: {analytics.session_count}   "
                f"Present: {analytics.present_pct:.1f}% ({analytics.present_count})   "
                f"Absent: {analytics.absent_pct:.1f}% ({analytics.absent_count})   "
                f"Late: {analytics.late_pct:.1f}% ({analytics.late_count})"
            )
            lines.append("0.15 0.18 0.25 rg")
            lines.append(f"BT /F2 9 Tf 36 {y_cursor} Td ({_escape_pdf_text(summary_line)}) Tj ET")
            y_cursor -= 18

        if page_idx == 1 and subject_breakdown:
            subj_parts = [f"{s.subject}: {s.attendance_rate:.0f}%" for s in list(subject_breakdown)[:4]]
            if subj_parts:
                subj_line = "Subjects  |  " + "   ".join(subj_parts)
                lines.append("0.28 0.34 0.44 rg")
                lines.append(f"BT /F1 8 Tf 36 {y_cursor} Td ({_escape_pdf_text(subj_line)}) Tj ET")
                y_cursor -= 16

        # Table header
        lines.append("0.93 0.95 0.98 rg")
        lines.append(f"36 {y_cursor - 5} 540 18 re f")
        lines.append("0.10 0.15 0.25 rg")
        lines.append(f"BT /F2 9 Tf 42 {y_cursor} Td (DATE) Tj ET")
        lines.append(f"BT /F2 9 Tf 118 {y_cursor} Td (SUBJECT) Tj ET")
        lines.append(f"BT /F2 9 Tf 236 {y_cursor} Td (ROLL) Tj ET")
        lines.append(f"BT /F2 9 Tf 285 {y_cursor} Td (STUDENT NAME) Tj ET")
        lines.append(f"BT /F2 9 Tf 505 {y_cursor} Td (STATUS) Tj ET")
        y_cursor -= 20

        if not chunk:
            lines.append("0.40 0.45 0.52 rg")
            lines.append(f"BT /F1 10 Tf 42 {y_cursor} Td (No attendance records match the current filter.) Tj ET")
        else:
            for rec in chunk:
                name_trimmed = rec.student_name[:34]
                subj_trimmed = rec.subject[:18]
                lines.append("0.12 0.14 0.18 rg")
                lines.append(f"BT /F3 9 Tf 42 {y_cursor} Td ({_escape_pdf_text(rec.date)}) Tj ET")
                lines.append(f"BT /F1 9 Tf 118 {y_cursor} Td ({_escape_pdf_text(subj_trimmed)}) Tj ET")
                lines.append(f"BT /F3 9 Tf 236 {y_cursor} Td ({rec.roll_no}) Tj ET")
                lines.append(f"BT /F1 9 Tf 285 {y_cursor} Td ({_escape_pdf_text(name_trimmed)}) Tj ET")
                lines.append(f"BT /F2 9 Tf 505 {y_cursor} Td ({_escape_pdf_text(rec.status)}) Tj ET")

                lines.append("0.88 0.90 0.93 RG 0.5 w")
                lines.append(f"36 {y_cursor - 4} m 576 {y_cursor - 4} l S")
                y_cursor -= 16

        # Footer
        lines.append("0.45 0.50 0.58 rg")
        lines.append(
            f"BT /F1 8 Tf 36 28 Td (Attendance Tracker  |  Page {page_idx} of {total_pages}) Tj ET"
        )
        page_streams.append("\n".join(lines).encode("latin-1", errors="replace"))

    pdf_bytes = _build_pdf_bytes(page_streams)
    path.write_bytes(pdf_bytes)
    return len(rows)


def export_attendance_json(
    file_path: str | Path,
    records: Iterable[AttendanceRecord],
    *,
    analytics: AnalyticsSummary | None = None,
) -> int:
    """Export attendance records and optional analytics summary to JSON."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(records)

    payload: dict[str, object] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(rows),
        "records": [asdict(rec) for rec in rows],
    }

    if analytics is not None:
        payload["analytics"] = {
            "total_students": analytics.total_students,
            "total_records": analytics.total_records,
            "session_count": analytics.session_count,
            "present_pct": analytics.present_pct,
            "absent_pct": analytics.absent_pct,
            "late_pct": analytics.late_pct,
        }

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return len(rows)
