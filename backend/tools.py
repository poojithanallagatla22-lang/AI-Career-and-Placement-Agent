"""Tools that create drafts. Nothing is sent: the student approves first."""
from datetime import datetime, timezone


def email_draft(student: dict, job: dict) -> str:
    skills = ", ".join(student["all_skills"]) or "the skills I am learning"
    return (f"Subject: Application for {job['title']}\n\nDear {job['company']} Hiring Team,\n\n"
            f"I am applying for the {job['title']} role. My skills include {skills}.\n\n"
            f"Regards,\n{student['name']}")


def calendar_file(tasks: list) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TechTitans//CareerAgent//EN"]
    for t in tasks:
        lines += ["BEGIN:VEVENT", f"UID:task-{t['id']}-{t['due']}@career-agent", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{t['due'].replace('-', '')}", f"SUMMARY:{t['title']}",
                  "END:VEVENT"]
    return "\r\n".join(lines + ["END:VCALENDAR"]) + "\r\n"
