# AI Fashion Assistant — Backend ↔ Frontend Rendering Contract

## Smooth ChatGPT / Gemini Style Streaming UI Architecture

Purpose:
Single source document for implementing backend + frontend rendering architecture.

Goal:
Build a premium AI chatbot that smoothly renders markdown, text, weather cards, images, galleries, tables, product cards, outfit recommendations, comparisons, shopping suggestions, and streaming text.

---

## Core Principle

Backend should return structured message parts.
Frontend should render components.

---

## Recommended System Design

User Query
→ Fast Intent Detection
→ Smart Router
→ Direct LLM / Tools / DB
→ Structured Part Generator
→ SSE Stream
→ Frontend Real-time Renderer

---

## Master Message Schema

```ts
type Message = {
  id: string
  role: "user" | "assistant"
  status: "streaming" | "done" | "error"
  parts: MessagePart[]
  meta?: {
    intent?: string
    confidence?: number
    latencyMs?: number
  }
  createdAt: string
}
```

## Message Part Schema

```ts
type MessagePart =
 | MarkdownPart
 | WeatherPart
 | ImagePart
 | GalleryPart
 | TablePart
 | ProductPart
 | OutfitPart
```

---

## Example Parts

### Markdown

```json
{
 "id":"p1",
 "type":"markdown",
 "content":"I planned 3 looks for your Goa trip."
}
```

### Weather

```json
{
 "id":"p2",
 "type":"weather",
 "data":{
   "location":"Goa",
   "temp":31,
   "condition":"Sunny"
 }
}
```

### Gallery

```json
{
 "id":"p3",
 "type":"gallery",
 "title":"Trip Looks",
 "items":[
   {"image":"url1","title":"Day 1"},
   {"image":"url2","title":"Day 2"}
 ]
}
```

### Table

```json
{
 "id":"p4",
 "type":"table",
 "title":"Packing Checklist",
 "columns":["Item","Need"],
 "rows":[["Shirt","Yes"],["Shoes","Yes"]]
}
```

---

## Streaming Protocol (SSE)

POST /api/chat/stream

### Events

start:
event:start
data:{"messageId":"msg_1"}

delta_text:
event:delta_text
data:{"text":"Planning your Goa trip..."}

block:
event:block
data:{"type":"weather","data":{"temp":31}}

done:
event:done
data:{}

---

## Frontend Rendering

```tsx
<MessageBubble>
 {message.parts.map(renderPart)}
</MessageBubble>
```

```tsx
function renderPart(part){
 switch(part.type){
   case "markdown": return <MarkdownBlock />
   case "weather": return <WeatherCard />
   case "gallery": return <GalleryBlock />
   case "table": return <TableBlock />
   default: return null
 }
}
```

---

## Performance Best Practices

Backend:
- FastAPI async
- SSE
- Redis
- Parallel tool calls
- GPT-5 mini for synthesis

Frontend:
- React.memo
- react-virtual
- lazy images
- skeleton loaders

---

## Golden Rule

Backend handles intelligence.
Frontend handles beauty.
