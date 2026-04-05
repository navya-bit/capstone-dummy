# Getting Started - Legal AI Co-Pilot Frontend

## Prerequisites

- **Node.js** 18.0 or higher
- **npm** 9.0 or higher
- **Backend** running at `http://localhost:8000`

Verify Node.js is installed:
```bash
node --version    # Should be v18+
npm --version     # Should be 9.0+
```

## Quick Start

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

Open `http://localhost:5173` in your browser.

You should see the Legal AI Co-Pilot landing page with:
- Large heading "Legal AI Co-Pilot"
- Three feature cards
- "Start Reviewing" button
- Footer with technology stack

### 3. Navigate to Analysis Page

Click **"Start Reviewing"** to access the main analysis interface:

**Left Panel (Sidebar)**
- Conversation History
- Shows past questions
- "Clear History" button

**Center Panel (Chat)**
- Past conversation messages
- Input textarea for new questions
- Character counter and send button

**Right Panel (Upload)**
- Upload contract area (drag & drop)
- Accepts PDF and TXT files only
- Shows extracted clauses after upload
- "Start Full Review" button

### 4. Try a Sample Query

In the chat input, type:
```
What is the risk with a marking-only confidentiality clause?
```

Press **Ctrl+Enter** (or Cmd+Enter) to send.

You should see:
- Loading animation with steps:
  - ✓ Searching 3,200 historical contracts...
  - ✓ Querying knowledge graph...
  - ✓ Retrieving playbook positions...
  - ⟳ Generating analysis...
- Agent response parsed into cards:
  - **Red RISK card**: Shows identified risk, severity, replacement text
  - Or **Blue ASSESSMENT card**: If acceptable with recommendation
  - Or **Grey ESCALATION card**: If outside playbook scope

### 5. Upload a Contract

Click the upload area or drag a PDF/TXT file:

**Success Flow:**
1. File uploads (progress bar)
2. Shows "✓ Upload Successful" with clause count
3. Lists first 5 clauses
4. "Start Full Review" button appears

Click **"Start Full Review"** to navigate to ReviewPage:
- Risk dashboard with 4 severity counts
- Horizontal risk bar showing distribution
- Collapsible clause cards with analysis for each

## File Upload Format

**Supported Files:**
- `.pdf` - PDF documents (1 MB - 50 MB)
- `.txt` - Plain text files

**Expected Format:**
Files should contain NDA clauses or full NDA text. The backend will:
1. Extract individual clauses
2. Analyze each for risks
3. Compare against playbook
4. Generate recommendations

## Common Tasks

### Clear Conversation History
1. Click **"New Session"** button in header
2. Confirms dialog appears (if implemented)
3. All messages disappear, conversation restarts fresh

### Check Backend Status
Status indicators in header (top right):
- 🟢 Green dot = Connected/Ready
- 🔴 Red dot = Disconnected/Error

Hover over dots to see:
- Neo4j status
- ChromaDB status
- LLM (Groq) status

Also shows: "3,200 contracts | 33 playbook entries"

### Download Analysis as HTML
(Currently placeholder button, would generate report)

### Navigate Between Pages

| URL | Page | Purpose |
|-----|------|---------|
| `/` | Home | Landing page with features |
| `/analysis` | Analysis | Main chat interface |
| `/review` | Review | Full contract review results |

Click "Back to Analysis" on ReviewPage to return to chat.

## Development Tips

### Enable DevTools
- **React DevTools Chrome Extension**: Install to inspect components
- **Browser DevTools**: F12 to debug JavaScript

### Network Debugging
1. Open DevTools → Network tab
2. Send a chat message
3. You'll see `POST /api/query` requests to `http://localhost:8000`
4. View request/response bodies to debug

### Update Component Styling
All styles use Tailwind classes. To modify:

1. Edit component JSX files (add/remove Tailwind classes)
2. No CSS recompilation needed - Vite watches and recompiles
3. Browser auto-refreshes (HMR - Hot Module Replacement)

Example:
```jsx
// Change button color
<button className="bg-blue-600 hover:bg-blue-700">  // ← Edit here
  Send
</button>
```

### Modify Colors
To change severity colors:
1. Open `tailwind.config.js`
2. Update the colors in `theme.extend.colors`
3. Components using `bg-critical-red`, etc. will update automatically

### Debug Message Parsing
In browser console:
```javascript
// Get last message blocks
import { parseAgentResponse } from './utils/parseAgentResponse.js'
const rawText = "**RISK IDENTIFIED**\n..."
const blocks = parseAgentResponse(rawText)
console.log(blocks)
```

## Troubleshooting

### 404 errors from API
**Problem**: "Cannot GET /api/query" or similar

**Solution**:
- Verify backend is running: `npm run dev` in the backend directory
- Check backend is on port 8000: `http://localhost:8000/api/health`
- Check frontend's `src/services/api.js` baseURL is correct

### File upload not working
**Problem**: Upload button disabled or no response

**Solution**:
- Check file is PDF or TXT (not Word, Excel, etc.)
- File size shouldn't exceed 50 MB
- Check Network tab for upload response
- Verify backend `/api/upload` endpoint works

### Chat not responding
**Problem**: "Analyzing..." spinner never stops

**Solution**:
- Check Network tab - is query request completing?
- Look for errors in browser console
- Backend might be slow - wait up to 2 minutes
- Try smaller/simpler question first
- Check health indicators in header

### Tailwind styles not showing
**Problem**: No styling, plain HTML appearance

**Solution**:
```bash
# Rebuild Tailwind CSS
npm run build

# Or during dev, restart server
npm run dev
```

### Node modules corrupted
**Problem**: Various npm/build errors

**Solution**:
```bash
rm -r node_modules package-lock.json  # or use rm -recurse  in PowerShell
npm install
npm run dev
```

## IDE Setup (VS Code)

### Recommended Extensions
```
Tailwind CSS IntelliSense (bradlc.vscode-tailwindcss)
ES7+ React/Redux/React-Native snippets (dsznajder.es7-react-js-snippets)
ESLint (dbaeumer.vscode-eslint)
Prettier - Code formatter (esbenp.prettier-vscode)
```

### Settings (.vscode/settings.json)
```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "[jsx]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "tailwindCSS.experimental.classRegex": [
    ["clsx\\(([^)]*)\\)", "(?:'|\"|`)([^']*)(?:'|\"|`)"]
  ]
}
```

## Building for Production

```bash
npm run build
```

Generates optimized files in `dist/`:
- `index.html` - Entry point
- `assets/index-*.css` - Minified styles
- `assets/index-*.js` - Minified bundle

To test production build locally:
```bash
npm run preview
```

Opens `http://localhost:4173` with production build.

## Deployment

### Static Hosting (Netlify, Vercel, etc.)
Deploy the `dist/` directory.

**Environment Variables** (if needed):
```
VITE_API_URL=https://api.example.com
```

Update `src/services/api.js` to use `import.meta.env.VITE_API_URL`.

## Performance Notes

### Build Size
- Unminified: ~303 KB JavaScript
- Bundle size: ~96 KB gzipped
- CSS: ~7 KB minified, ~1.8 KB gzipped

### Optimization Opportunities
- Remove lucide-react icons you don't use
- Lazy-load pages with React.lazy()
- Add code splitting for large components
- Use React Profiler to find slow renders

## Next Steps

1. ✅ Frontend running at `http://localhost:5173`
2. ✅ Backend running at `http://localhost:8000`
3. Try uploading a sample NDA contract
4. Explore different types of queries
5. Check contract metadata linking (click contract IDs)
6. Test full contract review end-to-end

## Getting Help

### Check Logs
- **Frontend**: Browser console (F12 → Console tab)
- **Backend**: Terminal output where backend is running
- **Network**: DevTools → Network tab

### Verify API Responses
Backend endpoints should return:

```javascript
// POST /api/query response
{
  "answer": "**RISK IDENTIFIED**\n...",
  "question": "What is...",
  "timestamp": "2024-03-23T15:30:00Z"
}

// GET /api/health response
{
  "status": "ok",
  "neo4j": "connected",
  "chromadb": "connected",
  "llm": "ready",
  "contract_count": 3200,
  "playbook_count": 33
}
```

Happy analyzing! 🎉
