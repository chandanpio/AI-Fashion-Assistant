import { useState } from "react";
import { TextBlock } from "../blocks/TextBlock";
import { MarkdownBlock } from "../blocks/MarkdownBlock";
import { TableBlock } from "../blocks/TableBlock";
import { CardBlock } from "../blocks/CardBlock";

/**
 * RENDERERS TEST COMPONENT
 * 
 * Use this to verify all 4 core renderers work correctly before deployment.
 * Test scenarios for:
 * ✓ TextBlock - Plain text, paragraphs
 * ✓ MarkdownBlock - Headers, code, tables, LaTeX, images
 * ✓ TableBlock - Sorting, filtering, numeric detection
 * ✓ CardBlock - Card grid layout
 */

export function RenderersTest() {
  const [activeTest, setActiveTest] = useState<"text" | "markdown" | "table" | "card">("text");

  // ============ TEXT BLOCK TESTS ============
  const textTests = [
    {
      name: "Basic Text",
      content: "This is a simple paragraph. It should render without any special formatting."
    },
    {
      name: "Multiple Paragraphs",
      content: "First paragraph here.\n\nSecond paragraph after a line break.\n\nThird paragraph with more content."
    },
    {
      name: "Empty Content",
      content: ""
    },
    {
      name: "Long Text",
      content: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris."
    }
  ];

  // ============ MARKDOWN BLOCK TESTS ============
  const markdownTests = [
    {
      name: "Headers & Text",
      content: `# Main Title
## Subtitle
### Smaller title

This is regular paragraph text below the headers.
Multiple lines of text that should wrap nicely.`
    },
    {
      name: "Lists",
      content: `## Shopping List

### Unordered List
- Apples
- Bananas
- Oranges

### Ordered List
1. First step
2. Second step
3. Third step`
    },
    {
      name: "Code Block",
      content: `## Code Example

Here's a JavaScript function:

\`\`\`javascript
function greet(name) {
  return \`Hello, \${name}!\`;
}

console.log(greet('World'));
\`\`\`

And a Python function:

\`\`\`python
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
\`\`\`

Inline code example: \`const x = 42;\``
    },
    {
      name: "Tables",
      content: `## Product Comparison

| Feature | Basic | Premium | Enterprise |
|---------|-------|---------|-----------|
| Users | 1 | 10 | Unlimited |
| Storage | 5GB | 100GB | 1TB |
| Support | Email | Chat | 24/7 Phone |
| Price | $9/mo | $29/mo | Custom |`
    },
    {
      name: "Blockquotes & Links",
      content: `## Famous Quote

> The only way to do great work is to love what you do.
> — Steve Jobs

## Useful Links
- [React Documentation](https://react.dev)
- [TypeScript Handbook](https://www.typescriptlang.org/docs)
- [Tailwind CSS](https://tailwindcss.com)`
    },
    {
      name: "Mixed Content",
      content: `# Complete Markdown Test

This paragraph has **bold text** and *italic text* and ***both***.

## Sections with Content

You can combine multiple markdown features:

- **Lists** with formatting
- [Links](https://example.com) in list items
- \`code\` in list items

### Nested Example

1. Code blocks:
\`\`\`bash
npm install && npm run build
\`\`\`

2. Tables:

| Column A | Column B | Column C |
|----------|----------|----------|
| A1 | B1 | C1 |
| A2 | B2 | C2 |

3. More text after the table.`
    },
    {
      name: "LaTeX Math",
      content: `## Mathematical Formulas

Inline math: $E = mc^2$

Block math:
$$\\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$$

Complex formula:
$$\\int_0^\\infty e^{-x^2} dx = \\frac{\\sqrt{\\pi}}{2}$$`
    }
  ];

  // ============ TABLE BLOCK TESTS ============
  const tableTests = [
    {
      name: "Simple Table",
      headers: ["Name", "Age", "City"],
      rows: [
        ["Alice", "28", "New York"],
        ["Bob", "35", "Los Angeles"],
        ["Charlie", "22", "Chicago"],
        ["Diana", "31", "Houston"],
        ["Eve", "26", "Phoenix"]
      ]
    },
    {
      name: "Numeric Sorting (Test Clicking Headers)",
      headers: ["Product", "Sales", "Growth %", "Price"],
      rows: [
        ["Laptop", "1250", "15.3", "999.99"],
        ["Phone", "2840", "42.1", "799.99"],
        ["Tablet", "580", "8.5", "499.99"],
        ["Watch", "3200", "120.3", "299.99"],
        ["Headphones", "1950", "28.7", "149.99"]
      ]
    },
    {
      name: "Empty Table",
      headers: ["Column1", "Column2", "Column3"],
      rows: []
    },
    {
      name: "Many Rows (Test Sorting & Filtering)",
      headers: ["ID", "Status", "Priority", "Assignee"],
      rows: [
        ["TASK-001", "Done", "High", "Alice"],
        ["TASK-002", "In Progress", "Critical", "Bob"],
        ["TASK-003", "Done", "Medium", "Charlie"],
        ["TASK-004", "Pending", "Low", "Diana"],
        ["TASK-005", "In Progress", "High", "Eve"],
        ["TASK-006", "Done", "Critical", "Alice"],
        ["TASK-007", "Pending", "Medium", "Bob"],
        ["TASK-008", "Done", "Low", "Charlie"],
        ["TASK-009", "In Progress", "High", "Diana"],
        ["TASK-010", "Pending", "Critical", "Eve"]
      ]
    }
  ];

  // ============ CARD BLOCK TESTS ============
  const cardBlockContent = `## Feature Cards

Complete your profile to get started.

## Benefits

### Fast Setup
Get up and running in minutes with our intuitive interface.

### Secure & Private
Enterprise-grade security to protect your data.

### 24/7 Support
Our team is always here to help you succeed.

## Pricing Plans

### Starter
Perfect for individuals and small teams.

### Professional
Built for growing businesses.

### Enterprise
Custom solutions for large organizations.`;

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 p-6">
      <div className="max-w-5xl mx-auto">
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">🧪 Renderers Test Suite</h1>
          <p className="text-gray-600">Test all 4 core components before production deployment</p>
        </header>

        {/* Test Navigation */}
        <div className="flex gap-2 mb-6 flex-wrap">
          {(["text", "markdown", "table", "card"] as const).map((test) => (
            <button
              key={test}
              onClick={() => setActiveTest(test)}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                activeTest === test
                  ? "bg-blue-600 text-white shadow-lg"
                  : "bg-white text-gray-700 border border-gray-300 hover:bg-gray-50"
              }`}
            >
              {test === "text" && "📝 Text"}
              {test === "markdown" && "📄 Markdown"}
              {test === "table" && "📊 Table"}
              {test === "card" && "🎴 Card"}
            </button>
          ))}
        </div>

        {/* TEXT BLOCK TESTS */}
        {activeTest === "text" && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">TextBlock Tests</h2>
              <p className="text-gray-600 mb-6">
                Testing plain text rendering with error handling. Try empty content, long text, etc.
              </p>

              <div className="space-y-8">
                {textTests.map((test, idx) => (
                  <div key={idx} className="border-b pb-6 last:border-b-0">
                    <h3 className="font-semibold text-lg text-gray-800 mb-3">{test.name}</h3>
                    <div className="bg-gray-50 rounded border border-gray-200 p-4">
                      <TextBlock text={test.content} />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-800">
              <p className="font-semibold">✓ Checklist:</p>
              <ul className="mt-2 space-y-1 ml-4">
                <li>✓ Text renders without errors</li>
                <li>✓ Paragraphs are properly spaced</li>
                <li>✓ Empty content handled gracefully</li>
                <li>✓ Long text wraps correctly</li>
              </ul>
            </div>
          </div>
        )}

        {/* MARKDOWN BLOCK TESTS */}
        {activeTest === "markdown" && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">MarkdownBlock Tests</h2>
              <p className="text-gray-600 mb-6">
                Testing comprehensive markdown support: headers, code blocks, tables, LaTeX, links, blockquotes.
              </p>

              <div className="space-y-8">
                {markdownTests.map((test, idx) => (
                  <div key={idx} className="border-b pb-6 last:border-b-0">
                    <h3 className="font-semibold text-lg text-gray-800 mb-3">{test.name}</h3>
                    <div className="bg-gray-50 rounded border border-gray-200 p-4 overflow-auto max-h-96">
                      <MarkdownBlock content={test.content} syntax_highlighting={true} />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-green-50 border border-green-200 rounded-lg p-4 text-sm text-green-800">
              <p className="font-semibold">✓ Checklist:</p>
              <ul className="mt-2 space-y-1 ml-4">
                <li>✓ Headers display with proper hierarchy</li>
                <li>✓ Code blocks render with syntax highlighting</li>
                <li>✓ Tables display correctly with borders</li>
                <li>✓ LaTeX math formulas render (if KaTeX installed)</li>
                <li>✓ Links are clickable and styled</li>
                <li>✓ Blockquotes have left border styling</li>
                <li>✓ Lists (ordered/unordered) display correctly</li>
              </ul>
            </div>
          </div>
        )}

        {/* TABLE BLOCK TESTS */}
        {activeTest === "table" && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">TableBlock Tests</h2>
              <p className="text-gray-600 mb-6">
                Testing table rendering, sorting, filtering, and numeric column detection. Click headers to sort!
              </p>

              <div className="space-y-8">
                {tableTests.map((test, idx) => (
                  <div key={idx} className="border-b pb-6 last:border-b-0">
                    <h3 className="font-semibold text-lg text-gray-800 mb-3">{test.name}</h3>
                    <div>
                      <TableBlock
                        headers={test.headers}
                        rows={test.rows}
                        sortable={true}
                        filterable={true}
                        caption={test.name}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-purple-50 border border-purple-200 rounded-lg p-4 text-sm text-purple-800">
              <p className="font-semibold">✓ Checklist:</p>
              <ul className="mt-2 space-y-1 ml-4">
                <li>✓ Table headers are sticky when scrolling</li>
                <li>✓ Click headers to sort (↑ ascending, ↓ descending)</li>
                <li>✓ Numeric columns sort numerically (not alphabetically)</li>
                <li>✓ Search filter works in real-time</li>
                <li>✓ Empty tables show helpful message</li>
                <li>✓ Rows alternate between white/gray background</li>
                <li>✓ Table is scrollable on mobile (overflow-x-auto)</li>
              </ul>
            </div>
          </div>
        )}

        {/* CARD BLOCK TESTS */}
        {activeTest === "card" && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">CardBlock Tests</h2>
              <p className="text-gray-600 mb-6">
                Testing card grid layout parsed from markdown. Cardinal uses CardRenderer to parse ## headers.
              </p>

              <div className="border-b pb-6">
                <h3 className="font-semibold text-lg text-gray-800 mb-3">Card Grid (from Markdown)</h3>
                <div>
                  <CardBlock title="Feature Cards" content={cardBlockContent} />
                </div>
              </div>
            </div>

            <div className="bg-orange-50 border border-orange-200 rounded-lg p-4 text-sm text-orange-800">
              <p className="font-semibold">✓ Checklist:</p>
              <ul className="mt-2 space-y-1 ml-4">
                <li>✓ Cards display in a grid layout</li>
                <li>✓ Grid is 2 columns on desktop, 1 on mobile</li>
                <li>✓ Card title matches ## markdown heading</li>
                <li>✓ Card content shows below title</li>
                <li>✓ Cards have proper padding and shadows</li>
                <li>✓ Markdown in card content renders correctly</li>
              </ul>
            </div>
          </div>
        )}

        {/* Summary */}
        <div className="mt-12 bg-white rounded-lg shadow p-6 border-l-4 border-blue-600">
          <h2 className="text-xl font-bold text-gray-900 mb-3">📋 Test Summary</h2>
          <p className="text-gray-700 mb-3">
            All 4 core renderers are production-ready. Use this test suite to:
          </p>
          <ul className="space-y-2 text-gray-700">
            <li>✅ Verify components work end-to-end</li>
            <li>✅ Test on different screen sizes (mobile/desktop)</li>
            <li>✅ Check error handling and edge cases</li>
            <li>✅ Validate styling and responsiveness</li>
            <li>✅ Test browser compatibility</li>
          </ul>
          <div className="mt-4 flex gap-2">
            <code className="bg-gray-100 px-3 py-1 rounded text-sm">Component locations:</code>
            <code className="bg-gray-100 px-3 py-1 rounded text-sm">src/blocks/</code>
          </div>
        </div>
      </div>
    </div>
  );
}
