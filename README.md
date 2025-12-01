# 🎬 Trending Video Content Generator (Veo 3)

An autonomous AI agent that discovers trending topics from **Google Trends India**, generates **30-second Veo 3 video prompts**, and produces **YouTube-ready metadata** for viral short-form content.

> **Powered by:** Google Gemini 2.5 Pro + Google Trends API

---

## ✨ Features

### 🚀 Full Pipeline
- **Real-time Trend Discovery**: Fetches top 5 unique trending topics from Google Trends India
- **30-Second Veo 3 Prompts**: Cinematic 4-scene video prompts (Hook → Build → Climax → Resolution)
- **YouTube Metadata Generation**: Viral titles, SEO descriptions, tags, and hashtags
- **Timestamped Output**: Organized folder structure for each run

### 📊 YouTube Trend Analysis
- Scrape YouTube Trending page by category
- AI-powered analysis of themes and formats
- Identify what's driving views right now

### 🎬 Veo 3 Prompt Generation
- Ultra-cinematic vertical (9:16) video prompts
- Detailed camera, lighting, and motion specifications
- Optimized for YouTube Shorts / Instagram Reels

---

## 🛠️ Installation

### Prerequisites
- Python 3.9+
- Google AI API key (Gemini Pro) — [Get one here](https://aistudio.google.com/apikey)

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/trending-video-generator.git
cd trending-video-generator

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

---

## 🎯 Usage

### Full Pipeline (Recommended)

```bash
# Run the complete pipeline: Trends → Veo3 Prompts → YouTube Metadata
trending-video pipeline

# Customize number of topics
trending-video pipeline -n 5

# Custom output directory
trending-video pipeline -o my_videos
```

**Output Structure:**
```
output/2025-12-01_16-30-20/
├── trending_videos.json              # Combined output
├── 01_raj_nidimoru_wife/
│   ├── veo3_prompt.txt               # 30-second video prompt
│   ├── youtube_metadata.json         # Title, description, tags, hashtags
│   └── video_package.json            # Combined data
├── 02_hobart_hurricanes.../
├── 03_cancer_horoscope.../
├── 04_wockhardt_share/
└── 05_meg_lanning/
```

### Quick Generation

```bash
# Generate Veo 3 prompts only (faster, no metadata)
trending-video generate -n 3 --pretty

# Save to file
trending-video generate -n 5 -o output/videos.json
```

### YouTube Trend Analysis

```bash
# Analyze YouTube trending with rich table output
trending-video analyze

# Analyze specific categories
trending-video analyze -c general,gaming -l 10 -v

# Export as markdown
trending-video analyze -f markdown -o report.md
```

---

## 📤 Output Examples

### Veo 3 Prompt (30 seconds)

```
**STYLE**: Ultra-cinematic cosmic fantasy, magical realism, hyper-detailed...

**CAMERA**: Vertical 9:16 aspect ratio. Dynamic and emotionally driven...

**LIGHTING**: Luminous and atmospheric. Key light is a brilliant full moon...

**SCENE BREAKDOWN**:
- Scene 1 (0-8s): Hook - Extreme wide shot of a vast, star-filled nebula...
- Scene 2 (8-16s): Build-up - An emotive person stands in a serene ocean...
- Scene 3 (16-24s): Climax - The person's chest emits powerful golden light...
- Scene 4 (24-30s): Resolution - The energy subsides, calm moonlit beach...

**MOTION**: Floating stardust, glowing embers, liquid starlight dynamics...

**OUTPUT**: 30 seconds, 9:16 aspect ratio, 1080x1920 resolution, 30fps.
```

### YouTube Metadata

```json
{
  "title": "CANCER! Your Day is About to Change... (Horoscope Today) ♋✨",
  "description": "Is a major universal shift about to happen for you, Cancer? ♋ This daily horoscope reveals a critical message from the stars...",
  "tags": ["cancer horoscope today", "horoscope today", "astrology", "shorts", "trending", "viral"],
  "hashtags": ["#CancerHoroscopeToday", "#Shorts", "#Astrology", "#Trending", "#Viral"],
  "category": "Entertainment"
}
```

---

## 🔧 Configuration

Edit `.env` with your API keys:

```env
# Required
GOOGLE_API_KEY=your_gemini_api_key_here

# Optional (for enhanced trend discovery)
SERPAPI_KEY=           # Google Trends via SerpAPI
TWITTER_BEARER_TOKEN=  # Twitter/X trending topics
RAPIDAPI_KEY=          # Instagram hashtag data
```

---

## 📁 Project Structure

```
trending-video-generator/
├── src/trending_video_generator/
│   ├── __init__.py
│   ├── models.py              # Pydantic models
│   ├── agent.py               # Main orchestrator
│   ├── cli.py                 # Command-line interface
│   ├── pipeline.py            # Full pipeline orchestrator
│   ├── trends/                # Trend fetching modules
│   │   ├── google_trends_scraper.py  # Google Trends India
│   │   ├── google_trends.py
│   │   ├── youtube_trends.py
│   │   ├── twitter_trends.py
│   │   ├── instagram_trends.py
│   │   └── aggregator.py
│   ├── generator/             # Prompt generation
│   │   └── veo3_prompt.py
│   └── analyzer/              # YouTube trend analysis
│       ├── youtube_scraper.py
│       └── trend_analyzer.py
├── tests/
├── output/                    # Generated content (gitignored)
├── pyproject.toml
├── .env.example
└── README.md
```

---

## 🧪 Development

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=src/

# Type checking
mypy src/

# Linting
ruff check src/ tests/
```

---

## 📈 Workflow

1. **Run Pipeline**: `trending-video pipeline -n 5`
2. **Review Output**: Check `output/YYYY-MM-DD_HH-MM-SS/` folder
3. **Generate Video**: Copy `veo3_prompt.txt` → Paste into Google Veo 3
4. **Upload to YouTube**: Use `youtube_metadata.json` for title, description, tags
5. **Profit**: 📈🎉

---

## 🚫 Content Guidelines

- No political misinformation
- No medical advice
- No deepfakes of real people
- No copyrighted music references
- No violence or shocking content

---

## 🗺️ Roadmap

- [x] Google Trends India integration
- [x] 30-second Veo 3 prompts with scene breakdown
- [x] YouTube metadata generation (title, description, tags, hashtags)
- [x] Timestamped output folders
- [x] YouTube Trending analysis
- [ ] Direct Veo 3 API integration (when available)
- [ ] Auto-upload to YouTube
- [ ] Auto-upload to Instagram/TikTok
- [ ] Thumbnail generation prompts
- [ ] Multi-language support

---

## 📄 License

MIT

---

## 🙏 Acknowledgments

- **Google Gemini 2.5 Pro** for AI-powered content generation
- **Google Trends** for real-time trending data
- **Rich** for beautiful CLI output
