#!/usr/bin/env python3
"""
Application Tracker

Manages the job_search_tracker.csv file to track all job applications.
Supports adding, updating, and listing applications.

Usage:
    python scripts/track_application.py add --company "Baoss" --role "SOC Analyst N2" --status applied
    python scripts/track_application.py update --company "Baoss" --status interview
    python scripts/track_application.py list
    python scripts/track_application.py stats
    python scripts/track_application.py export
"""

import csv
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
TRACKER_FILE = PROJECT_ROOT / "job_search_tracker.csv"

FIELDS = [
    "date", "company", "sector", "role", "role_type",
    "channel", "status", "contact_person", "fit_rating",
    "notes", "cv_file", "cover_letter_file", "source"
]

VALID_STATUSES = [
    "found", "evaluated", "applying", "applied",
    "interview", "offer", "rejected", "withdrawn", "no_response"
]


def read_tracker() -> list:
    """Read all applications from the tracker."""
    if not TRACKER_FILE.exists():
        return []

    with open(TRACKER_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_tracker(applications: list):
    """Write all applications to the tracker."""
    with open(TRACKER_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for app in applications:
            writer.writerow(app)


def add_application(args):
    """Add a new application to the tracker."""
    apps = read_tracker()

    # Check for duplicate
    for app in apps:
        if app["company"].lower() == args.company.lower() and app["role"].lower() == args.role.lower():
            print(f"WARNING: Application for {args.company} - {args.role} already exists (status: {app['status']})")
            print("Use 'update' to change the status.")
            return

    new_app = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "company": args.company,
        "sector": args.sector or "",
        "role": args.role,
        "role_type": args.role_type or "",
        "channel": args.channel or "",
        "status": args.status or "found",
        "contact_person": args.contact or "",
        "fit_rating": args.fit or "",
        "notes": args.notes or "",
        "cv_file": args.cv_file or "",
        "cover_letter_file": args.cl_file or "",
        "source": args.source or "",
    }

    apps.append(new_app)
    write_tracker(apps)
    print(f"Added: {args.company} - {args.role} (status: {new_app['status']})")


def update_application(args):
    """Update an existing application's status."""
    apps = read_tracker()
    found = False

    for app in apps:
        if app["company"].lower() == args.company.lower():
            if args.role and app["role"].lower() != args.role.lower():
                continue

            old_status = app["status"]
            if args.status:
                app["status"] = args.status
            if args.notes:
                app["notes"] = args.notes
            if args.contact:
                app["contact_person"] = args.contact
            if args.fit:
                app["fit_rating"] = args.fit

            found = True
            print(f"Updated: {app['company']} - {app['role']}")
            print(f"  Status: {old_status} -> {app['status']}")
            if args.notes:
                print(f"  Notes: {app['notes']}")

    if not found:
        print(f"No application found for company '{args.company}'")
        if args.role:
            print(f"  (role filter: {args.role})")

    write_tracker(apps)


def list_applications(args):
    """List all applications."""
    apps = read_tracker()

    if not apps:
        print("No applications tracked yet.")
        print("Use 'add' to record an application.")
        return

    # Filter by status if specified
    if args.status:
        apps = [a for a in apps if a["status"] == args.status]

    print(f"\n{'Date':<12} {'Company':<20} {'Role':<30} {'Status':<15} {'Fit':<6}")
    print("-" * 85)

    for app in apps:
        print(f"{app['date']:<12} {app['company']:<20} {app['role']:<30} {app['status']:<15} {app['fit_rating']:<6}")

    print(f"\nTotal: {len(apps)} application(s)")


def show_stats(args):
    """Show application statistics."""
    apps = read_tracker()

    if not apps:
        print("No applications tracked yet.")
        return

    status_counts = {}
    for app in apps:
        status = app["status"]
        status_counts[status] = status_counts.get(status, 0) + 1

    total = len(apps)
    print(f"\nApplication Statistics ({total} total)")
    print("-" * 40)

    for status in VALID_STATUSES:
        count = status_counts.get(status, 0)
        if count > 0:
            pct = (count / total) * 100
            bar = "#" * int(pct / 5)
            print(f"  {status:<15} {count:>3} ({pct:5.1f}%) {bar}")

    # Conversion rates
    applied = status_counts.get("applied", 0)
    interview = status_counts.get("interview", 0)
    offer = status_counts.get("offer", 0)

    if applied > 0:
        print(f"\n  Interview rate: {interview}/{applied} ({interview/applied*100:.1f}%)")
    if interview > 0:
        print(f"  Offer rate: {offer}/{interview} ({offer/interview*100:.1f}%)")


def export_json(args):
    """Export tracker data as JSON."""
    apps = read_tracker()
    print(json.dumps(apps, indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="Job Application Tracker")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # add
    add_parser = subparsers.add_parser("add", help="Add a new application")
    add_parser.add_argument("--company", required=True)
    add_parser.add_argument("--role", required=True)
    add_parser.add_argument("--sector", default="")
    add_parser.add_argument("--role-type", default="")
    add_parser.add_argument("--channel", default="")
    add_parser.add_argument("--status", default="found", choices=VALID_STATUSES)
    add_parser.add_argument("--contact", default="")
    add_parser.add_argument("--fit", default="")
    add_parser.add_argument("--notes", default="")
    add_parser.add_argument("--cv-file", default="")
    add_parser.add_argument("--cl-file", default="")
    add_parser.add_argument("--source", default="")

    # update
    update_parser = subparsers.add_parser("update", help="Update an application")
    update_parser.add_argument("--company", required=True)
    update_parser.add_argument("--role", default=None)
    update_parser.add_argument("--status", choices=VALID_STATUSES)
    update_parser.add_argument("--notes", default=None)
    update_parser.add_argument("--contact", default=None)
    update_parser.add_argument("--fit", default=None)

    # list
    list_parser = subparsers.add_parser("list", help="List all applications")
    list_parser.add_argument("--status", choices=VALID_STATUSES, help="Filter by status")

    # stats
    subparsers.add_parser("stats", help="Show statistics")

    # export
    subparsers.add_parser("export", help="Export as JSON")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        "add": add_application,
        "update": update_application,
        "list": list_applications,
        "stats": show_stats,
        "export": export_json,
    }

    commands[args.command](args)


if __name__ == "__main__":
    main()
