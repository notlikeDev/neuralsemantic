# SCREEP - Social Media Content Extraction & Export Platform

## Project Overview
SCREEP is a desktop application for collecting and processing social media content to create high-quality training datasets for Large Language Models (LLMs). Built with Tauri (Rust + React), it operates completely offline after initial content collection, ensuring privacy and data control.

## Technical Architecture

### Core Stack
- **Frontend**: React 18+ with TypeScript
- **Backend**: Tauri (Rust) with Tokio async runtime
- **Data Collection**: Python subprocesses (Instaloader, yt-dlp, gallery-dl)
- **Database**: SQLite with SQLx for type-safe operations
- **Styling**: Tailwind CSS (dark theme only)

### Key Technologies
- **Rust Dependencies**: Tauri 1.5+, SQLx, Tokio, Reqwest, Serde
- **Python Dependencies**: Instaloader 4.14+, yt-dlp, gallery-dl, Pillow
- **Frontend**: React, TypeScript, Tailwind CSS

## Application Features

### 1. Multi-Platform Content Collection
- Instagram: Posts, Stories, Reels, IGTV
- YouTube: Videos, Shorts, Playlists
- TikTok: Videos, Collections
- Target Types: Profiles, Hashtags, Locations, Playlists

### 2. Dataset Export Formats
- ChatML format for conversational AI
- Alpaca format for instruction tuning
- Custom formats with configurable templates

### 3. Advanced Data Management
- Content deduplication using file hashing
- Metadata preservation and enrichment
- Engagement metrics tracking
- Media quality selection

### 4. Session & Authentication
- Secure credential storage using OS keyring
- Session persistence across restarts
- Multi-account support
- 2FA handling capabilities

## Database Schema

### Primary Tables
1. **collections**: Download task management
2. **content_items**: Individual media metadata
3. **export_datasets**: Training dataset configurations
4. **export_items**: Dataset-content mapping
5. **app_config**: System settings
6. **session_management**: Authentication persistence

## Security & Privacy

### Data Protection
- All processing remains local
- No cloud communication after downloads
- Secure credential storage
- Automatic sensitive data cleanup

### Network Security
- SSL/TLS verification
- Rate limiting to avoid blocks
- User agent rotation
- Proxy support

## Performance Optimizations

### Concurrent Operations
- Async/await throughout Rust backend
- Thread pool for CPU-intensive tasks
- Concurrent downloads with limits
- Progress reporting via channels

### Memory Management
- Streaming file processing
- Lazy loading with pagination
- Weak references for caching
- Efficient metadata structures

### Storage Optimization
- Content deduplication
- Efficient directory structures
- Metadata compression
- Automatic cleanup routines

## User Interface

### Design Principles
- Pure black background (#000000)
- White text (#FFFFFF)
- Single accent color for interactions
- Fixed desktop layout (1200px+ width)

### Core Components
- Dashboard with real-time status
- Collection manager with configuration
- Progress monitor with live updates
- Data browser with search/filtering
- Export wizard with guided steps
- Settings panel for configuration

## Development Workflow

### Build Requirements
- Rust 1.70+ with Cargo
- Python 3.9+ with pip
- Node.js 18+ with npm
- SQLite 3.35+
- Git for version control

### Testing Strategy
- Unit tests for Rust core functions
- Integration tests for Python communication
- Component tests for React frontend
- End-to-end workflow testing

### Deployment
- Cross-platform support (Windows, macOS, Linux)
- Bundled Python runtime
- Auto-update mechanism
- Comprehensive documentation