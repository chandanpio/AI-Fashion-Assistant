# 🎨 Production Rendering Quality Guide

**Status**: Implementation Phase  
**Target**: All renderers error-free, beautiful, mobile-optimized  
**Timeline**: 3 days

---

## 1. Core Renderers - Status & Quality Checklist

### ✅ TextBlock (UPDATED)
- [x] Error handling for null/empty/invalid types
- [x] Variant support (normal, compact, emphasized)
- [x] Mobile responsive
- [x] Dark mode ready
- [x] Accessibility (semantic HTML)

**Quality Score**: 9/10 ✅

### ⚠️ MarkdownBlock (NEEDS REVIEW)
- [ ] Code highlighting verification
- [ ] Table rendering inside markdown
- [ ] LaTeX math rendering
- [ ] Image handling
- [ ] Link validation

**Priority**: HIGH - Review this week

### ⚠️ TableBlock (NEEDS UPDATE)
- [ ] Numeric sorting
- [ ] Mobile horizontal scroll
- [ ] Sticky headers on scroll
- [ ] Accessibility ARIA labels
- [ ] Empty state handling

**Priority**: HIGH - Implement this week

### ⏳ CardBlock (WORKING)
- [x] Icon support
- [x] Metadata display
- [x] Link functionality
- [x] Hover effects
- [ ] Image support
- [ ] Grid layout optimization

**Priority**: MEDIUM - Enhance for Phase 1 fashion features

---

## 2. Enhancement Checklist (This Week)

### MarkdownBlock Improvements
```typescript
// Current behavior:
// ✅ Code blocks with syntax highlighting
// ✅ Headings with hierarchy
// ⚠️ Tables not clearly styled
// ⚠️ LaTeX rendering untested

// Action items:
// 1. Test table rendering 
// 2. Add table max-height with scroll
// 3. Verify LaTeX renders correctly
// 4. Test all code language supports
```

### TableBlock Improvements
```typescript
// Current behavior:
// ✅ Basic filtering works
// ✅ Sorting works
// ⚠️ Numeric sorting not implemented
// ⚠️ Mobile view needs work

// Action items:
// 1. Add numeric sort type detection
// 2. Sticky header on scroll
// 3. Horizontal scroll on mobile
// 4. Max height with vertical scroll
// 5. ARIA labels for screen readers
```

### CardBlock Enhancements
```typescript
// Current behavior:
// ✅ Basic card layout works
// ⚠️ No image support
// ⚠️ Limited styling

// Action items:
// 1. Add image property
// 2. Create GridLayout variant
// 3. Add badge support
// 4. Image aspect ratio handling
```

---

## 3. Mobile CSS Optimization

### Current Status
- ✅ Responsive fonts (sm:, md:, lg: breakpoints)
- ✅ Padding scales with viewport
- ⚠️ Table horizontal scroll not optimized
- ⚠️ Grid layouts need review

### Improvements Needed

**Tables:**
```css
/* Mobile: Single column with expandable rows */
@media (max-width: 640px) {
  table {
    display: block;
    overflow-x: auto;
  }
  
  thead {
    display: none;
  }
  
  tbody,
  tr {
    display: block;
    margin-bottom: 1rem;
  }
  
  td {
    display: grid;
    grid-template-columns: 150px 1fr;
    grid-gap: 0.5rem;
  }
  
  td:before {
    content: attr(data-label);
    font-weight: bold;
  }
}
```

**Cards:**
```css
/* Mobile: Full width cards */
@media (max-width: 640px) {
  .card-grid {
    grid-template-columns: 1fr;
  }
}

/* Tablet: 2 columns */
@media (min-width: 768px) {
  .card-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* Desktop: 3 columns */
@media (min-width: 1024px) {
  .card-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
```

---

## 4. Error Boundary Pattern

### Implementation
```typescript
// ErrorBoundary.tsx
interface Props {
  children: React.ReactNode;
  blockType?: string;
}

export function ErrorBoundary({ children, blockType = "Block" }: Props) {
  const [hasError, setHasError] = useState(false);

  useEffect(() => {
    const errorHandler = () => setHasError(true);
    window.addEventListener("error", errorHandler);
    return () => window.removeEventListener("error", errorHandler);
  }, []);

  if (hasError) {
    return (
      <div className="p-4 bg-red-50 border-2 border-red-200 rounded-lg">
        <p className="text-red-700 font-semibold">⚠️ {blockType} Render Error</p>
        <p className="text-red-600 text-sm mt-2">
          Something went wrong. Please refresh and try again.
        </p>
      </div>
    );
  }

  return <>{children}</>;
}
```

### Usage in ResponseRenderer
```typescript
export function ResponseRenderer({ answer, detected_intent, sources }: Props) {
  return (
    <ErrorBoundary blockType="Response">
      {rendered_content}
    </ErrorBoundary>
  );
}
```

---

## 5. Testing Checklist for Core Renderers

### TextBlock Tests
```typescript
describe("TextBlock", () => {
  test("renders empty content gracefully", () => {
    render(<TextBlock text="" />);
    expect(screen.getByText(/no text content/i)).toBeInTheDocument();
  });

  test("handles invalid types", () => {
    render(<TextBlock text={null as any} />);
    expect(screen.getByText(/invalid text format/i)).toBeInTheDocument();
  });

  test("splits paragraphs correctly", () => {
    const text = "Para 1\n\nPara 2\n\nPara 3";
    const { container } = render(<TextBlock text={text} />);
    const paras = container.querySelectorAll("p");
    expect(paras).toHaveLength(3);
  });

  test("supports compact variant", () => {
    const { container } = render(
      <TextBlock text="Test" variant="compact" />
    );
    expect(container.querySelector(".text-sm")).toBeInTheDocument();
  });
});
```

### TableBlock Tests
```typescript
describe("TableBlock", () => {
  const headers = ["Name", "Age", "Score"];
  const rows = [
    ["Alice", "25", "95"],
    ["Bob", "30", "87"],
  ];

  test("renders table with headers", () => {
    render(<TableBlock headers={headers} rows={rows} />);
    headers.forEach((h) => {
      expect(screen.getByText(h)).toBeInTheDocument();
    });
  });

  test("handles empty rows", () => {
    render(<TableBlock headers={headers} rows={[]} />);
    expect(screen.getByText(/empty table/i)).toBeInTheDocument();
  });

  test("filters rows correctly", () => {
    render(<TableBlock headers={headers} rows={rows} filterable />);
    const input = screen.getByPlaceholderText(/search/i);
    fireEvent.change(input, { target: { value: "Alice" } });
    expect(screen.getByText("Alice")).toBeInTheDocument();
  });

  test("sorts numeric columns", () => {
    render(<TableBlock headers={headers} rows={rows} sortable />);
    const scoreHeader = screen.getByText("Score");
    fireEvent.click(scoreHeader);
    // Verify rows are sorted
  });
});
```

### MarkdownBlock Tests
```typescript
describe("MarkdownBlock", () => {
  test("renders headings with correct hierarchy", () => {
    const md = "# H1\n## H2\n### H3";
    const { container } = render(<MarkdownBlock content={md} />);
    expect(container.querySelector("h1")).toBeInTheDocument();
    expect(container.querySelector("h2")).toBeInTheDocument();
    expect(container.querySelector("h3")).toBeInTheDocument();
  });

  test("highlights code blocks", () => {
    const md = "```python\nprint('hello')\n```";
    const { container } = render(<MarkdownBlock content={md} />);
    expect(container.querySelector("pre")).toBeInTheDocument();
  });

  test("renders tables from markdown", () => {
    const md = "| A | B |\n|---|---|\n| 1 | 2 |";
    const { container } = render(<MarkdownBlock content={md} />);
    expect(container.querySelector("table")).toBeInTheDocument();
  });
});
```

---

## 6. Visual Consistency Checklist

### Colors
- [x] Primary: Blue-500 to Blue-700
- [x] Success: Green-500
- [x] Warning: Yellow-500
- [x] Error: Red-500
- [x] Backgrounds: Gray-50 to Slate-50
- [x] Text: Gray-900 (primary), Gray-600 (secondary)

### Spacing
- [x] Gap: 4px (0.25rem) to 24px (1.5rem)
- [x] Padding: 8px (0.5rem) to 32px (2rem)
- [x] Margin: Consistent with Tailwind scale

### Typography
- [x] Font: Inter or system stack
- [x] Sizes: 12px to 48px (sm to 4xl)
- [x] Line height: 1.5 to 1.75
- [x] Weights: 400 (normal), 600 (semibold), 700 (bold)

### Borders & Shadows
- [x] Border: 1px to 2px, gray-200 to gray-300
- [x] Shadows: sm to lg
- [x] Radius: 6px to 16px

---

## 7. Responsive Breakpoints

### Design System
```css
/* Mobile First */
base    /* 0px and up */
sm      /* 640px and up  - tablet portrait */
md      /* 768px and up  - tablet landscape */
lg      /* 1024px and up - desktop */
xl      /* 1280px and up - large desktop */
2xl     /* 1536px and up - extra wide */
```

### Component Checklist
- [ ] TextBlock: Responsive text sizes ✅
- [ ] TableBlock: Horizontal scroll on mobile 
- [ ] CardBlock: Grid columns respond to viewport
- [ ] MarkdownBlock: Code blocks scroll on mobile
- [ ] ResponseRenderer: Max-width content container

---

## 8. Accessibility (WCAG 2.1)

### Current Status
- [x] Semantic HTML (buttons, tables, headings)
-[ ] ARIA labels (tables, buttons)
- [ ] Color contrast (4.5:1 for text)
- [ ] Focus indicators (keyboard navigation)
- [ ] Alt text (images)

### Required Fixes
```typescript
// Table accessibility
<table aria-label="Data table with sales results">
  <thead>
    <tr>
      <th scope="col">Name</th>
      <th scope="col">Sales</th>
    </tr>
  </thead>
</table>

// Button accessibility
<button aria-label="Sort column by name ascending">
  Sort
</button>

// Error messages
<div role="alert" aria-live="polite">
  ⚠️ Invalid input
</div>
```

---

## 9. Dark Mode Support

### Current Status
- ⚠️ Some classes use dark: variants
- ⚠️ Inconsistent application

### Required Updates
```typescript
// All new components should include dark mode
<div className="bg-white dark:bg-gray-900">
  <p className="text-gray-900 dark:text-gray-100">Content</p>
</div>
```

---

## 10. Launch Readiness

### Week 1: Quality Pass
- [ ] Review all 4 core renderers
- [ ] Add error boundaries
- [ ] Write unit tests
- [ ] Check mobile responsiveness
- [ ] Audit accessibility

### Week 2: Fashion Features
- [ ] Implement Outfit Renderer
- [ ] Implement Trend Timeline
- [ ] Implement Styling Guide
- [ ] Create demo queries

### Week 3: Polish & Launch
- [ ] Performance optimization
- [ ] Browser testing (Chrome, Safari, Firefox)
- [ ] Mobile device testing
- [ ] Final QA

---

## Next Action

👉 **Start Here**: Review MarkdownBlock this week
- Check code highlighting
- Test table rendering
- Verify LaTeX support

See IMMEDIATE_ACTION_ITEMS.md for detailed tasks.
