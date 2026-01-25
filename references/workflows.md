# Zotero Workflow Examples

## Complete Workflow: Literature Review Creation

### Step 1: Initial Search
```javascript
// Search for papers on a topic (using local tools for speed)
const searchResults = zotero_local_zotero_search_items({
  query: "situated learning theory",
  qmode: "everything",
  limit: 15
});

// Alternative using cloud tools
const cloudSearchResults = zotero_cloud_zotero_search_items({
  query: "situated learning theory",
  qmode: "everything",
  limit: 15
});
```

### Step 2: Filter and Retrieve Metadata
```javascript
// Get metadata for relevant papers
const papers = [];
  for (const result of searchResults) {
    try {
      const metadata = zotero_local_zotero_item_metadata({
        item_key: result.key
      });
    
    // Filter by relevance (e.g., check abstract)
    if (metadata.abstract && metadata.abstract.includes("situated")) {
      papers.push({
        key: result.key,
        title: metadata.title,
        authors: metadata.authors,
        year: metadata.date ? metadata.date.substring(0, 4) : "Unknown",
        abstract: metadata.abstract.substring(0, 300) + "...",
        publication: metadata.publication,
        url: metadata.identifiers?.url,
        doi: metadata.identifiers?.doi
      });
    }
  } catch (error) {
    // Skip items with no metadata
  }
}
```

### Step 3: Format References
```javascript
// Format in APA7 style
const formattedReferences = papers.map(paper => {
  const authors = paper.authors ? paper.authors.split("; ").map(a => {
    const parts = a.split(", ");
    return parts.length === 2 ? `${parts[1]} ${parts[0].charAt(0)}.` : a;
  }).join(", & ") : "Unknown authors";
  
  return `${authors} (${paper.year}). ${paper.title}. *${paper.publication || "Unknown source"}*. ${paper.doi ? `https://doi.org/${paper.doi}` : paper.url || ""}`;
});
```

### Step 4: Create Summary
```javascript
// Generate thematic summary
const summary = {
  topic: "Situated Learning Theory",
  totalPapers: papers.length,
  keyPapers: papers.slice(0, 5).map(p => ({
    title: p.title,
    year: p.year,
    keyContribution: p.abstract.substring(0, 150)
  })),
  themes: [
    "Social nature of learning",
    "Communities of practice", 
    "Legitimate peripheral participation",
    "Power dynamics in learning",
    "Digital extensions"
  ]
};
```

## Workflow: Finding PDF Attachments

### Locate PDFs in Storage
```bash
# Find PDFs by author name
find ~/Zotero/storage -name "*.pdf" -type f -exec basename {} \; | grep -i "lave\|wenger"

# Find PDFs by title keywords  
find ~/Zotero/storage -name "*.pdf" -type f -exec basename {} \; | grep -i "situated learning"

# Get full paths
find ~/Zotero/storage -name "*Contu*" -type f
find ~/Zotero/storage -name "*Vaast*" -type f
```

### Extract Text from PDFs
```bash
# Extract first 200 lines
pdftotext "/home/guoxh/Zotero/storage/7AWBC2R2/Contu and Willmott - 2003 - Re-Embedding Situatedness The Importance of Power.pdf" - | head -200

# Extract abstract section (common patterns)
pdftotext "path/to/pdf" - | grep -i -A 5 -B 2 "abstract\|introduction"
```

## Workflow: Creating Obsidian Notes

### Basic Literature Note Template
```markdown
---
created: {{date}}
tags: [literature, {{topic}}]
aliases: [{{short-title}}]
---

# {{Paper Title}}

**Authors**: {{authors}}  
**Year**: {{year}}  
**Publication**: {{publication}}  
**DOI**: {{doi}}  
**URL**: {{url}}

## Abstract
{{abstract}}

## Key Concepts
- {{concept1}}
- {{concept2}}
- {{concept3}}

## Methodology
{{methodology}}

## Findings
{{findings}}

## Implications
{{implications}}

## Connections
- [[Related Paper 1]]
- [[Related Paper 2]]
- [[Concept Link]]

## Quotes
> "{{important quote}}"

## References
{{formatted-reference}}
```

### Complete Obsidian Integration
```javascript
// After retrieving paper metadata
const obsidianNote = `---
created: ${new Date().toISOString().split('T')[0]}
tags: [literature, situated-learning]
aliases: [${paper.title.substring(0, 30).replace(/[^a-zA-Z0-9]/g, '-')}]
---

# ${paper.title}

**Authors**: ${paper.authors}  
**Year**: ${paper.year}  
**Publication**: ${paper.publication}  
${paper.doi ? `**DOI**: ${paper.doi}` : ''}
${paper.url ? `**URL**: ${paper.url}` : ''}

## Abstract
${paper.abstract}

## Key Concepts
- Social learning
- Communities of practice
- Legitimate peripheral participation

## Notes
${paper.notes || 'Add your notes here'}

## References
${formattedReferences[0]}
`;

// Save to Obsidian
write({
  filePath: `/home/guoxh/Obsidian/Inbox/${paper.title.substring(0, 50).replace(/[^a-zA-Z0-9]/g, '_')}.md`,
  content: obsidianNote
});
```

## Workflow: Batch Processing

### Process Multiple Papers
```javascript
// Search and process multiple papers with local tools
const processPapersLocal = async (topic, limit = 10) => {
  const results = zotero_local_zotero_search_items({
    query: topic,
    qmode: "titleCreatorYear",
    limit: limit
  });
  
  const processed = [];
  for (const result of results) {
    try {
      const metadata = zotero_local_zotero_item_metadata({
        item_key: result.key
      });
      
      // Try to get full text
      let fullText = "";
      try {
        fullText = zotero_local_zotero_item_fulltext({
          item_key: result.key
        });
      } catch (e) {
        // Fall back to PDF extraction if available
        fullText = "Full text not accessible via API";
      }
      
      processed.push({
        metadata,
        fullTextPreview: fullText.substring(0, 500),
        hasFullText: fullText.length > 0
      });
    } catch (error) {
      console.log(`Failed to process ${result.key}: ${error.message}`);
    }
  }
  
  return processed;
};

// Cloud version for remote access
const processPapersCloud = async (topic, limit = 10) => {
  const results = zotero_cloud_zotero_search_items({
    query: topic,
    qmode: "titleCreatorYear",
    limit: limit
  });
  
  const processed = [];
  for (const result of results) {
    try {
      const metadata = zotero_cloud_zotero_item_metadata({
        item_key: result.key
      });
      
      // Try to get full text
      let fullText = "";
      try {
        fullText = zotero_cloud_zotero_item_fulltext({
          item_key: result.key
        });
      } catch (e) {
        fullText = "Full text not accessible via API";
      }
      
      processed.push({
        metadata,
        fullTextPreview: fullText.substring(0, 500),
        hasFullText: fullText.length > 0
      });
    } catch (error) {
      console.log(`Failed to process ${result.key}: ${error.message}`);
    }
  }
  
  return processed;
};
```

## Troubleshooting Workflows

### When Full Text API Fails
1. Check if item is an attachment vs. main item
2. Search for PDF in storage directory
3. Use `pdftotext` to extract content
4. Consider if item has full text permissions

### When Search Returns Few Results
1. Try `qmode: "everything"` for broader search
2. Use different keyword combinations
3. Check spelling and synonyms
4. Search by author names instead of topics

### When Metadata is Incomplete
1. Check identifiers (DOI, URL) for alternative sources
2. Look for attached notes in Zotero
3. Search external databases with available info
4. Manually supplement missing information