# Zotero Patterns and Commands

## Common Search Patterns

### By Topic
```javascript
// Broad topic search (local)
zotero_local_zotero_search_items({
  query: "machine learning applications",
  qmode: "everything",
  limit: 20
});

// Broad topic search (cloud)
zotero_cloud_zotero_search_items({
  query: "machine learning applications",
  qmode: "everything",
  limit: 20
});

// Specific subfield (local)
zotero_local_zotero_search_items({
  query: "deep learning neural networks",
  qmode: "titleCreatorYear",
  limit: 10
});
```

### By Author
```javascript
// Single author (local)
zotero_local_zotero_search_items({
  query: "Geoffrey Hinton",
  qmode: "titleCreatorYear"
});

// Single author (cloud)
zotero_cloud_zotero_search_items({
  query: "Geoffrey Hinton",
  qmode: "titleCreatorYear"
});

// Multiple authors (OR search) with local fallback to cloud
function searchAuthors(authors) {
  try {
    return zotero_local_zotero_search_items({
      query: authors,
      qmode: "everything"
    });
  } catch (error) {
    return zotero_cloud_zotero_search_items({
      query: authors,
      qmode: "everything"
    });
  }
}
```

### By Publication
```javascript
// Journal-specific (local)
zotero_local_zotero_search_items({
  query: "Nature machine intelligence",
  qmode: "titleCreatorYear"
});

// Journal-specific (cloud)
zotero_cloud_zotero_search_items({
  query: "Nature machine intelligence",
  qmode: "titleCreatorYear"
});

// Conference proceedings with automatic tool selection
function searchPublication(publication, useLocal = true) {
  const tool = useLocal ? zotero_local_zotero_search_items : zotero_cloud_zotero_search_items;
  return tool({
    query: publication,
    qmode: "everything"
  });
}
```

### By Year Range
```javascript
// Recent papers (local)
zotero_local_zotero_search_items({
  query: "2023 2024",
  qmode: "everything"
});

// Recent papers (cloud)
zotero_cloud_zotero_search_items({
  query: "2023 2024",
  qmode: "everything"
});

// Year range search with tool preference
function searchByYearRange(startYear, endYear, preferLocal = true) {
  const query = `${startYear} ${endYear}`;
  if (preferLocal) {
    try {
      return zotero_local_zotero_search_items({
        query: query,
        qmode: "everything"
      });
    } catch (error) {
      return zotero_cloud_zotero_search_items({
        query: query,
        qmode: "everything"
      });
    }
  } else {
    return zotero_cloud_zotero_search_items({
      query: query,
      qmode: "everything"
    });
  }
}
```

## Metadata Extraction Patterns

### Complete Citation Information
```javascript
const getCompleteCitation = (itemKey, useLocal = true) => {
  let metadata;
  if (useLocal) {
    try {
      metadata = zotero_local_zotero_item_metadata({
        item_key: itemKey
      });
    } catch (error) {
      metadata = zotero_cloud_zotero_item_metadata({
        item_key: itemKey
      });
    }
  } else {
    metadata = zotero_cloud_zotero_item_metadata({
      item_key: itemKey
    });
  }
  
  return {
    apa7: formatAPA7(metadata),
    bibtex: formatBibtex(metadata),
    chicago: formatChicago(metadata),
    mla: formatMLA(metadata)
  };
};

function formatAPA7(meta) {
  const authors = meta.authors ? meta.authors.split("; ").map(a => {
    const [last, first] = a.split(", ");
    return first ? `${last}, ${first.charAt(0)}.` : a;
  }).join(", & ") : "Unknown";
  
  const year = meta.date ? meta.date.substring(0, 4) : "n.d.";
  const title = meta.title || "Untitled";
  const publication = meta.publication ? `*${meta.publication}*` : "";
  const volume = meta.volume ? `*${meta.volume}*` : "";
  const issue = meta.issue ? `(${meta.issue})` : "";
  const pages = meta.pages ? `, ${meta.pages}` : "";
  const doi = meta.identifiers?.doi ? ` https://doi.org/${meta.identifiers.doi}` : "";
  
  return `${authors} (${year}). ${title}. ${publication}${volume}${issue}${pages}.${doi}`;
}
```

### Abstract Analysis
```javascript
const analyzeAbstract = (abstract) => {
  const sentences = abstract.split('. ');
  return {
    wordCount: abstract.split(' ').length,
    sentenceCount: sentences.length,
    keyTerms: extractKeyTerms(abstract),
    hasMethodology: abstract.toLowerCase().includes('method') || abstract.toLowerCase().includes('study'),
    hasFindings: abstract.toLowerCase().includes('find') || abstract.toLowerCase().includes('result'),
    hasImplications: abstract.toLowerCase().includes('implication') || abstract.toLowerCase().includes('contribute')
  };
};
```

## PDF Management Patterns

### Find and Process PDFs
```bash
# Pattern 1: Find all PDFs and list with sizes
find ~/Zotero/storage -name "*.pdf" -type f -exec ls -lh {} \; | head -20

# Pattern 2: Find PDFs modified recently
find ~/Zotero/storage -name "*.pdf" -type f -mtime -7 | head -10

# Pattern 3: Find large PDFs (>10MB)
find ~/Zotero/storage -name "*.pdf" -type f -size +10M | head -10
```

### PDF Text Extraction Commands
```bash
# Extract first page
pdftotext "file.pdf" - -f 1 -l 1

# Extract specific pages (e.g., abstract is often on page 2)
pdftotext "file.pdf" - -f 2 -l 2

# Extract with layout preservation
pdftotext -layout "file.pdf" -

# Count pages
pdfinfo "file.pdf" | grep Pages

# Search for specific terms in PDF
pdftotext "file.pdf" - | grep -i "abstract\|introduction\|method\|result\|conclusion"
```

## Integration Patterns

### With Obsidian
```javascript
// Create literature note with connections
const createLiteratureNote = (paper, connections = []) => {
  return `---
created: ${new Date().toISOString().split('T')[0]}
tags: [literature, ${paper.tags || 'paper'}]
aliases: [${paper.title.substring(0, 30).replace(/[^a-zA-Z0-9]/g, '-')}]
---

# ${paper.title}

## Metadata
**Authors**: ${paper.authors}  
**Year**: ${paper.year}  
**DOI**: ${paper.doi || 'None'}  
**URL**: ${paper.url || 'None'}

## Abstract
${paper.abstract || 'No abstract available'}

## Key Points
${paper.keyPoints || '- Add key points here'}

## Connections
${connections.map(c => `- [[${c}]]`).join('\n')}

## Notes
${paper.notes || 'Add your notes here'}

## References
${paper.citation || 'Add citation here'}
`;
};
```

### With Bash for Batch Processing
```bash
#!/bin/bash
# Batch extract text from recent PDFs
RECENT_PDFS=$(find ~/Zotero/storage -name "*.pdf" -type f -mtime -30)

for pdf in $RECENT_PDFS; do
  filename=$(basename "$pdf" .pdf)
  txt_file="/tmp/${filename}.txt"
  
  echo "Processing: $filename"
  pdftotext "$pdf" "$txt_file"
  
  # Extract first 500 characters for preview
  head -c 500 "$txt_file"
  echo "..."
done
```

## Error Handling Patterns

### Graceful Fallbacks with Cloud/Local Support
```javascript
const getPaperContent = async (itemKey) => {
  // Try local full text first (fastest)
  try {
    const fullText = zotero_local_zotero_item_fulltext({
      item_key: itemKey
    });
    return { source: 'local_api', content: fullText };
  } catch (localApiError) {
    // Try cloud full text
    try {
      const fullText = zotero_cloud_zotero_item_fulltext({
        item_key: itemKey
      });
      return { source: 'cloud_api', content: fullText };
    } catch (cloudApiError) {
      try {
        // Fallback to PDF extraction
        const pdfPath = findPDFByItemKey(itemKey);
        if (pdfPath) {
          const text = extractTextFromPDF(pdfPath);
          return { source: 'pdf', content: text };
        }
      } catch (pdfError) {
        // Final fallback to abstract
        try {
          const metadata = zotero_local_zotero_item_metadata({
            item_key: itemKey
          });
          return { source: 'abstract_local', content: metadata.abstract || 'No content available' };
        } catch (localMetaError) {
          try {
            const metadata = zotero_cloud_zotero_item_metadata({
              item_key: itemKey
            });
            return { source: 'abstract_cloud', content: metadata.abstract || 'No content available' };
          } catch (cloudMetaError) {
            return { source: 'none', content: 'Unable to retrieve content' };
          }
        }
      }
    }
  }
};
```

### Retry Logic
```javascript
const retryOperation = async (operation, maxRetries = 3) => {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await operation();
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
    }
  }
};

// Usage with local fallback to cloud
const metadata = await retryOperation(() => {
  try {
    return zotero_local_zotero_item_metadata({ item_key: itemKey });
  } catch (localError) {
    return zotero_cloud_zotero_item_metadata({ item_key: itemKey });
  }
});
```

## Performance Patterns

### Batch Processing with Limits
```javascript
const processBatch = (itemKeys, batchSize = 5, delay = 1000) => {
  const results = [];
  
  for (let i = 0; i < itemKeys.length; i += batchSize) {
    const batch = itemKeys.slice(i, i + batchSize);
    
    // Process batch in parallel with local tools
    const batchResults = batch.map(key => 
      zotero_local_zotero_item_metadata({ item_key: key })
    );
    
    results.push(...batchResults);
    
    // Delay between batches to avoid rate limiting
    if (i + batchSize < itemKeys.length) {
      await new Promise(resolve => setTimeout(resolve, delay));
    }
  }
  
  return results;
};
```

### Caching Strategy
```javascript
const cache = new Map();

const getCachedMetadata = (itemKey) => {
  if (cache.has(itemKey)) {
    return cache.get(itemKey);
  }
  
  let metadata;
  try {
    metadata = zotero_local_zotero_item_metadata({
      item_key: itemKey
    });
  } catch (error) {
    metadata = zotero_cloud_zotero_item_metadata({
      item_key: itemKey
    });
  }
  
  cache.set(itemKey, metadata);
  return metadata;
};
```