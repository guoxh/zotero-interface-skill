# Zotero Interface Skill

A Zotero reference management interface skill for OpenCode (and other AI coding agents).

## Features

- **🔍 Smart Search**: Search Zotero library by topic, author, keywords, or tags
- **📚 Metadata Retrieval**: Get complete bibliographic information including authors, titles, publications, abstracts
- **📄 Full Text Access**: Access paper content through Zotero API or direct PDF extraction
- **📝 Citation Formatting**: Generate references in APA7 and other academic styles
- **📓 Obsidian Integration**: Create structured literature notes in Obsidian markdown format
- **⚡ Batch Processing**: Efficiently handle multiple papers with automated workflows
- **📊 Library Analysis**: Analyze your Zotero collection with built-in analytics tools

## Prerequisite

### Set up the Zotero MCP server

Install the Zotero MCP server from: https://github.com/54yyyu/zotero-mcp

Once installed, you can set up one or both of two MCP servers for different access methods:

1. **Local Method** (Recommended): Faster, reads your local Zotero database directly
   - Uses tools prefixed with `zotero_local_*` (e.g., `zotero_local_zotero_search_items`)
   - Requires local Zotero installation with database file

2. **Web API Method**: Access via Zotero web API, works remotely
   - Uses tools prefixed with `zotero_cloud_*` (e.g., `zotero_cloud_zotero_search_items`)
   - Fallback when local Zotero isn't running or for cloud access

The skill documentation provides examples using both tool sets with graceful fallback patterns.

## Installation

Put the content of this repo into the skills directory of your AI coding agent.

For OpenCode:

   ```bash
   git clone https://github.com/guoxh/zotero-interface-skill.git ~/.config/opencode/skills/zotero-interface
   ```
OpenCode will automatically detect and load the skill from the source files

## Configuration

### Zotero Paths
The skill automatically detects Zotero installation at:
- Database: `~/Zotero/zotero.sqlite`
- Storage: `~/Zotero/storage/`

### Custom Paths
Modify paths in scripts if your Zotero installation is elsewhere:
```bash
# In extract_zotero_pdfs.sh
ZOTERO_STORAGE="/custom/path/to/Zotero/storage"
```
## Skill Structure

OpenCode loads skills from source directories containing a `SKILL.md` file with proper frontmatter. This skill follows the standard OpenCode skill structure:

```
zotero-interface/
├── SKILL.md                    # Main skill file with frontmatter metadata
├── README.md                   # This documentation file
├── references/                 # Progressive disclosure reference files
│   ├── workflows.md           # Detailed workflow examples
│   └── patterns.md            # Common patterns and commands
└── scripts/                    # Utility scripts
    ├── extract_zotero_pdfs.sh # PDF extraction utility
    └── zotero_analyzer.py     # Library analysis tool
```

### How OpenCode Loads This Skill
1. OpenCode scans the skills directory for subdirectories
2. Looks for `SKILL.md` files with valid YAML frontmatter
3. Reads the `name` and `description` fields for skill triggering
4. Loads the skill body when triggered based on user requests
5. References files are loaded on-demand for progressive disclosure

## Integration

### With Obsidian
The skill includes templates for creating structured literature notes in Obsidian:
- Automatic frontmatter generation
- Proper citation formatting
- Tag-based organization
- Wikilink connections between related papers

### With Other OpenCode Skills
- **PDF Skill**: Advanced PDF processing and extraction
- **Obsidian Skills**: Enhanced note creation and management
- **Document Skills**: Professional document formatting

### Dependencies
- `pdftotext` (part of poppler-utils) for PDF extraction
- Python 3.6+ for analyzer script
- SQLite3 for direct database access (optional)

