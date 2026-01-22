#!/bin/bash

# extract_zotero_pdfs.sh
# Extract text from Zotero PDFs and organize by topic

set -e

ZOTERO_STORAGE="$HOME/Zotero/storage"
OUTPUT_DIR="${1:-/tmp/zotero_extracts}"
TOPIC="${2:-}"

mkdir -p "$OUTPUT_DIR"

echo "Extracting PDFs from Zotero storage..."
echo "Storage: $ZOTERO_STORAGE"
echo "Output: $OUTPUT_DIR"
echo "Topic filter: ${TOPIC:-none}"

# Count total PDFs
TOTAL_PDFS=$(find "$ZOTERO_STORAGE" -name "*.pdf" -type f | wc -l)
echo "Found $TOTAL_PDFS PDFs"

# Extract text from PDFs
EXTRACTED=0
FAILED=0

find "$ZOTERO_STORAGE" -name "*.pdf" -type f | while read -r pdf; do
    filename=$(basename "$pdf" .pdf)
    
    # Apply topic filter if specified
    if [[ -n "$TOPIC" ]]; then
        if ! echo "$filename" | grep -qi "$TOPIC"; then
            continue
        fi
    fi
    
    txt_file="$OUTPUT_DIR/${filename}.txt"
    
    echo "Processing: $filename"
    
    if pdftotext "$pdf" "$txt_file" 2>/dev/null; then
        # Get word count
        words=$(wc -w < "$txt_file" 2>/dev/null || echo 0)
        
        # Extract first 200 chars for preview
        preview=$(head -c 200 "$txt_file" 2>/dev/null | tr -d '\n' || echo "No text extracted")
        
        # Create metadata file
        cat > "$OUTPUT_DIR/${filename}.meta" <<EOF
source: $pdf
extracted: $(date -Iseconds)
word_count: $words
preview: $preview...
EOF
        
        ((EXTRACTED++))
        echo "  ✓ Extracted $words words"
    else
        echo "  ✗ Failed to extract"
        ((FAILED++))
    fi
done

# Create summary
cat > "$OUTPUT_DIR/summary.txt" <<EOF
Zotero PDF Extraction Summary
=============================
Date: $(date)
Total PDFs found: $TOTAL_PDFS
Successfully extracted: $EXTRACTED
Failed: $FAILED
Output directory: $OUTPUT_DIR
Topic filter: ${TOPIC:-none}

Extracted files:
$(find "$OUTPUT_DIR" -name "*.txt" -type f | wc -l) text files
$(find "$OUTPUT_DIR" -name "*.meta" -type f | wc -l) metadata files
EOF

echo ""
echo "Extraction complete!"
echo "Summary saved to: $OUTPUT_DIR/summary.txt"
echo "Extracted $EXTRACTED PDFs (failed: $FAILED)"