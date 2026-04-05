# Frontend Architecture

## Overview

The Legal AI Co-Pilot frontend is a React 18 single-page application (SPA) that provides a professional interface for lawyers to analyze NDA contracts using an AI backend.

## Component Hierarchy

```
App
├── HomePage
├── MainLayout
│   ├── Header
│   │   └── [Health status indicators]
│   ├── AnalysisPage
│   │   ├── Sidebar
│   │   │   └── [Conversation history items]
│   │   ├── ChatHistory
│   │   │   ├── ChatMessage (user)
│   │   │   ├── ChatMessage (assistant)
│   │   │   │   └── ResultsPanel
│   │   │   │       ├── RiskCard
│   │   │   │       │   ├── SeverityBadge
│   │   │   │       │   └── ContractLink
│   │   │   │       │       └── ContractMetadataPanel
│   │   │   │       ├── AssessmentCard
│   │   │   │       └── EscalationCard
│   │   │   └── [Loading skeleton]
│   │   ├── ChatInput
│   │   └── ContractUpload
│   │       └── UploadProgress
│   └── ReviewPage
│       ├── ReviewSummary
│       └── ClauseReviewCard[]
│           └── ResultsPanel
```

## State Management Strategy

The app uses **React Hooks** for state management (no Redux/Zustand). Two custom hooks encapsulate domain logic:

### `useChatStore()` Hook

Manages the Q&A conversation flow:

```javascript
const chatStore = useChatStore()
// State:
chatStore.messages       // Array of {id, role, content, timestamp, blocks}
chatStore.isLoading      // Boolean - query in progress
chatStore.error          // String | null
chatStore.sessionId      // Always "default"

// Methods:
await chatStore.sendMessage(question)  // Send query to agent
await chatStore.clearHistory()          // Clear all messages
chatStore.setError(msg)                 // Set error state
```

### `useReviewStore()` Hook

Manages file upload and full contract review:

```javascript
const reviewStore = useReviewStore()
// State:
reviewStore.uploadedFile          // File | null
reviewStore.extractedClauses      // string[] - clause texts
reviewStore.reviewResults         // Array of review results with blocks
reviewStore.riskSummary           // {CRITICAL, HIGH, MEDIUM, LOW}
reviewStore.isUploading           // Boolean
reviewStore.isReviewing           // Boolean
reviewStore.uploadProgress        // 0-100
reviewStore.error                 // String | null

// Methods:
await reviewStore.uploadFile(file)  // Upload and extract
await reviewStore.startReview()     // Review extracted clauses
reviewStore.reset()                  // Clear all state
```

## Data Flow

### Conversation Flow

```
User types question in ChatInput
    ↓
ChatInput.onSend() calls chatStore.sendMessage()
    ↓
useChatStore adds user message to state, sets isLoading=true
    ↓
Calls queryAgent() API with question
    ↓
Response comes back with raw text
    ↓
parseAgentResponse() converts text → blocks array
    ↓
Assistant message added with blocks = [RISK | ASSESSMENT | ESCALATION][]
    ↓
ChatHistory re-renders, displays blocks via ResultsPanel
```

### Analysis Block Rendering

```
ResultsPanel receives blocks array
    ↓
For each block, check type:
  - type === "RISK"        → render <RiskCard>
  - type === "ASSESSMENT"  → render <AssessmentCard>
  - type === "ESCALATION"  → render <EscalationCard>
    ↓
Card components render structured fields (severity, clause type, etc)
    ↓
If block.contractIds found, render <ContractLink> for each ID
    ↓
On click, ContractLink fetches metadata and caches it
```

### Upload & Review Flow

```
User picks file in ContractUpload
    ↓
handleDrop/handleFileInput validates (PDF or TXT only)
    ↓
Calls reviewStore.uploadFile(file)
    ↓
useReviewStore simulates progress bar (setInterval)
    ↓
uploadContract() API call with FormData
    ↓
Response: {clauses: [...], filename, count}
    ↓
Extracted clauses displayed in upload panel
    ↓
User clicks "Start Full Review"
    ↓
AnalysisPage navigates to /review
    ↓
ReviewPage loads, calls reviewStore.startReview()
    ↓
reviewContract() API call with extracted clauses
    ↓
Response: {results: [{clause_text, analysis, blocks}], risk_summary}
    ↓
ReviewSummary shows dashboard with counts
    ↓
ClauseReviewCard[] shows each clause, collapsible by default severity
```

## API Service Layer

`src/services/api.js` is a centralized API client using Axios:

```javascript
const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 120000  // 2 minutes for slow LLM calls
})

// All requests go through this instance
// Error handling is uniform
// Can easily add request/response interceptors
```

**Design Benefits:**
- Single source of truth for API configuration
- Easy to add auth headers, logging, retry logic
- Decouples components from HTTP details
- Testable in isolation

## Response Parsing Pipeline

The `parseAgentResponse()` utility is critical. It:

1. Splits agent response into sections (split by `**SECTION_NAME**`)
2. For each section, detects block type:
   - Contains "RISK IDENTIFIED" → parseRiskBlock()
   - Contains "ASSESSMENT" → parseAssessmentBlock()
   - Contains "ESCALATION" or "UNR_RF_01" → parseEscalationBlock()
3. Uses regex to extract fields from each block:
   - `Clause Type\s*:\s*(.+?)` → clauseType
   - `Violation\s*:\s*(.+?)` → violation with ID extraction
   - etc.
4. For RISK blocks, calls `extractContractIds()` on justification text
5. Returns array of normalized blocks

**Example transformation:**

Raw agent text:
```
**RISK IDENTIFIED**
• Clause Type   : Definition of Confidential Information
• Violation     : CI_RF_01 - Missing oral designation
• Severity      : CRITICAL
```

Parsed block:
```javascript
{
  type: "RISK",
  clauseType: "Definition of Confidential Information",
  violationId: "CI_RF_01",
  violation: "CI_RF_01 - Missing oral designation",
  severity: "CRITICAL"
}
```

## Styling Architecture

- **Base styles**: `src/index.css` with Tailwind directives
- **Config**: `tailwind.config.js` defines custom colors & fonts
- **PostCSS**: `postcss.config.js` processes CSS (Tailwind → vendor prefixes)
- **No custom CSS files**: All styling via Tailwind utility classes

### Color System

Severity mappings:
- CRITICAL → `bg-critical-red` (#dc2626)
- HIGH → `bg-high-orange` (#ea580c)
- MEDIUM → `bg-medium-yellow` (#ca8a04)
- LOW → `bg-low-green` (#16a34a)

## Error Handling Strategy

Every component making API calls follows this pattern:

```javascript
const [data, setData] = useState(null)
const [isLoading, setIsLoading] = useState(false)
const [error, setError] = useState(null)

const fetchData = async () => {
  setIsLoading(true)
  setError(null)
  try {
    const result = await apiCall()
    setData(result)
  } catch (err) {
    setError(err.message || 'Unknown error')
  } finally {
    setIsLoading(false)
  }
}

// Render with conditional display
if (isLoading) return <Spinner />
if (error) return <ErrorAlert message={error} />
return <Content data={data} />
```

## Performance Optimizations

1. **Contract metadata caching** - Avoid re-fetching same contract:
   ```javascript
   const [cached, setCached] = useState({})
   if (cached[contractId]) {
     setMetadata(cached[contractId])
     return
   }
   ```

2. **Auto-scroll optimization** - Only scroll on new messages:
   ```javascript
   useEffect(() => {
     if (lastMessageRef.current) {
       lastMessageRef.current.scrollIntoView({behavior: 'smooth'})
     }
   }, [messages, isLoading])
   ```

3. **Textarea performance** - Calculate height on change:
   ```javascript
   textareaRef.current.style.height = Math.min(scrollHeight, 200) + 'px'
   ```

4. **Memoized parsing** - Parse once, store in message object:
   ```javascript
   const blocks = parseAgentResponse(response)
   const assistantMessage = { ...message, blocks }
   ```

## Routing

React Router v6 setup in `App.jsx`:

```
/ → HomePage (landing page)
/analysis → AnalysisPage (nested in MainLayout)
/review → ReviewPage (nested in MainLayout)
* → Navigate to /
```

`MainLayout` wraps analysis pages and provides Header + Outlet.

## Session Management

- Single session ID: `"default"`
- Passed to all API calls via `session_id` parameter
- "New Session" button in Header clears local state (messages, etc)
- Backend maintains separate session state if needed

## Keyboard Shortcuts

- **Ctrl+Enter** or **Cmd+Enter** in ChatInput → Send message
- **ESC** in response cards → Collapse details (could be added)

## Browser DevTools Debugging

React DevTools:
- Inspect component tree
- View hooks state (`useChatStore`, `useReviewStore`)
- Edit props on-the-fly

Network tab:
- Monitor API calls to backend
- Check response schemas
- Diagnose 404/timeout errors

## File Organization Principles

- **Feature-based structure**: Components grouped by feature (chat, upload, results)
- **Separation of concerns**: Logic in hooks/services, UI in components
- **Reusable components**: RiskCard, SeverityBadge, etc used across app
- **Utility functions**: Parsing logic isolated in utils/ folder

## Future Scaling Considerations

If app grows:
- Consider **Zustand** or **Jotai** for more complex state
- Add **React Query** for server state caching
- Extract CSS to CSS-in-JS or Styled Components if needed
- Add **Vitest** + **React Testing Library** for tests
- Consider **Storybook** for component documentation
