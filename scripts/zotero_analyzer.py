#!/usr/bin/env python3
"""
zotero_analyzer.py
Analyze Zotero library and generate reports
"""

import json
import sqlite3
import os
from pathlib import Path
from datetime import datetime
from collections import Counter


class ZoteroAnalyzer:
    def __init__(self, zotero_path=None):
        self.zotero_path = zotero_path or os.path.expanduser("~/Zotero")
        self.db_path = os.path.join(self.zotero_path, "zotero.sqlite")
        self.storage_path = os.path.join(self.zotero_path, "storage")

        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Zotero database not found at {self.db_path}")

    def connect(self):
        """Connect to Zotero SQLite database"""
        return sqlite3.connect(self.db_path)

    def get_item_count(self):
        """Get total number of items in library"""
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM items")
            return cursor.fetchone()[0]

    def get_item_types(self):
        """Count items by type"""
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT itemTypes.typeName, COUNT(*)
                FROM items
                JOIN itemTypes ON items.itemTypeID = itemTypes.itemTypeID
                GROUP BY itemTypes.typeName
                ORDER BY COUNT(*) DESC
            """)
            return dict(cursor.fetchall())

    def get_top_authors(self, limit=10):
        """Get most frequent authors"""
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT creators.lastName, COUNT(*)
                FROM itemCreators
                JOIN creators ON itemCreators.creatorID = creators.creatorID
                GROUP BY creators.lastName
                ORDER BY COUNT(*) DESC
                LIMIT ?
            """,
                (limit,),
            )
            return dict(cursor.fetchall())

    def get_recent_items(self, days=30):
        """Get items added in last N days"""
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT items.key, itemDataValues.value
                FROM items
                JOIN itemData ON items.itemID = itemData.itemID
                JOIN fields ON itemData.fieldID = fields.fieldID
                JOIN itemDataValues ON itemData.valueID = itemDataValues.valueID
                WHERE fields.fieldName = 'title'
                AND items.dateAdded > datetime('now', ?)
                ORDER BY items.dateAdded DESC
            """,
                (f"-{days} days",),
            )
            return cursor.fetchall()

    def get_items_with_pdfs(self):
        """Find items that have PDF attachments"""
        pdf_items = []
        storage_path = Path(self.storage_path)

        if storage_path.exists():
            for pdf_file in storage_path.rglob("*.pdf"):
                # Extract item key from directory name
                parent_dir = pdf_file.parent.name
                if len(parent_dir) == 8:  # Zotero item keys are 8 chars
                    pdf_items.append(
                        {
                            "item_key": parent_dir,
                            "pdf_path": str(pdf_file),
                            "filename": pdf_file.name,
                            "size": pdf_file.stat().st_size,
                        }
                    )

        return pdf_items

    def generate_report(self, output_file=None):
        """Generate comprehensive library report"""
        report = {
            "generated": datetime.now().isoformat(),
            "library_path": self.zotero_path,
            "database": self.db_path,
            "storage": self.storage_path,
            "stats": {
                "total_items": self.get_item_count(),
                "item_types": self.get_item_types(),
                "top_authors": self.get_top_authors(15),
                "recent_items_30d": len(self.get_recent_items(30)),
                "items_with_pdfs": len(self.get_items_with_pdfs()),
            },
            "pdf_analysis": {
                "total_pdfs": len(self.get_items_with_pdfs()),
                "pdfs_by_size": self._analyze_pdf_sizes(),
            },
        }

        if output_file:
            with open(output_file, "w") as f:
                json.dump(report, f, indent=2, default=str)

        return report

    def _analyze_pdf_sizes(self):
        """Analyze PDF file sizes"""
        pdfs = self.get_items_with_pdfs()
        size_ranges = {
            "tiny (<100KB)": 0,
            "small (100KB-1MB)": 0,
            "medium (1MB-5MB)": 0,
            "large (5MB-10MB)": 0,
            "huge (>10MB)": 0,
        }

        for pdf in pdfs:
            size_mb = pdf["size"] / (1024 * 1024)
            if size_mb < 0.1:
                size_ranges["tiny (<100KB)"] += 1
            elif size_mb < 1:
                size_ranges["small (100KB-1MB)"] += 1
            elif size_mb < 5:
                size_ranges["medium (1MB-5MB)"] += 1
            elif size_mb < 10:
                size_ranges["large (5MB-10MB)"] += 1
            else:
                size_ranges["huge (>10MB)"] += 1

        return size_ranges

    def search_pdfs_by_content(self, search_term, limit=10):
        """Search PDF content using pdftotext (requires pdftotext installed)"""
        import subprocess

        results = []
        pdfs = self.get_items_with_pdfs()

        for pdf in pdfs[:limit]:  # Limit for performance
            try:
                # Extract text from PDF
                text = subprocess.check_output(
                    ["pdftotext", pdf["pdf_path"], "-"],
                    stderr=subprocess.DEVNULL,
                    text=True,
                )

                # Search for term (case-insensitive)
                if search_term.lower() in text.lower():
                    # Get context around match
                    lines = text.split("\n")
                    matches = []
                    for i, line in enumerate(lines):
                        if search_term.lower() in line.lower():
                            context = " ".join(
                                lines[max(0, i - 1) : min(len(lines), i + 2)]
                            )
                            matches.append(context[:200])

                    results.append(
                        {
                            "item_key": pdf["item_key"],
                            "pdf_path": pdf["pdf_path"],
                            "filename": pdf["filename"],
                            "match_count": len(matches),
                            "sample_matches": matches[:3],
                        }
                    )
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue

        return results


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Analyze Zotero library")
    parser.add_argument("--report", action="store_true", help="Generate full report")
    parser.add_argument("--stats", action="store_true", help="Show basic statistics")
    parser.add_argument("--pdfs", action="store_true", help="List PDF attachments")
    parser.add_argument("--search", help="Search PDF content for term")
    parser.add_argument("--output", help="Output file for report")

    args = parser.parse_args()

    try:
        analyzer = ZoteroAnalyzer()

        if args.report or (not any([args.stats, args.pdfs, args.search])):
            report = analyzer.generate_report(args.output)
            print(json.dumps(report, indent=2, default=str))

        if args.stats:
            print(f"Total items: {analyzer.get_item_count()}")
            print(f"Item types: {analyzer.get_item_types()}")
            print(f"Top authors: {analyzer.get_top_authors(5)}")

        if args.pdfs:
            pdfs = analyzer.get_items_with_pdfs()
            print(f"Found {len(pdfs)} PDF attachments:")
            for pdf in pdfs[:10]:  # Show first 10
                size_mb = pdf["size"] / (1024 * 1024)
                print(f"  {pdf['filename']} ({size_mb:.1f} MB)")

        if args.search:
            results = analyzer.search_pdfs_by_content(args.search, limit=5)
            print(f"Found {len(results)} PDFs containing '{args.search}':")
            for result in results:
                print(f"  {result['filename']} ({result['match_count']} matches)")
                for match in result["sample_matches"][:2]:
                    print(f"    ...{match}...")

    except Exception as e:
        print(f"Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
