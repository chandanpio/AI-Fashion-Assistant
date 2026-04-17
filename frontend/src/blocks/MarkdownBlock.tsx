import { useState } from 'react';
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { atomDark } from 'react-syntax-highlighter/dist/esm/styles/prism';
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeRaw from "rehype-raw";
import rehypeKatex from "rehype-katex";
import 'katex/dist/katex.min.css';

type Props = {
  content: string;
  syntax_highlighting?: boolean;
};

export function MarkdownBlock({ content, syntax_highlighting = true }: Props) {
  const [imageErrors, setImageErrors] = useState<Set<string>>(new Set());
  
  if (!content || typeof content !== 'string' || content.trim().length === 0) {
    return (
      <div className="p-4 bg-yellow-50 border border-yellow-200 rounded text-yellow-700 text-sm">
        No content to display
      </div>
    );
  }
  
  const handleImageError = (src: string) => {
    setImageErrors(prev => new Set([...prev, src]));
  };
  
  console.log(`📝 MarkdownBlock Full Content:`, content);
  console.log(`   Length: ${content.length}, Lines: ${content.split('\n').length}`);
  
  return (
    <div className="markdown-block text-gray-900 space-y-4 text-base leading-7">
      <ReactMarkdown
        disallowedElements={["script", "style"]}
        unwrapDisallowed={false}
        components={{
          // Top-level paragraph - like intro text
          p: ({ children }) => (
            <p className="mb-3 text-gray-800 font-normal leading-7 text-base">
              {children}
            </p>
          ),
          
          // Headings with clear hierarchy
          h1: ({ children }) => (
            <h1 className="text-4xl font-bold mt-8 mb-4 text-gray-950 leading-snug">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="text-2xl font-bold mt-7 mb-3 text-gray-950 leading-tight">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="text-lg font-bold mt-5 mb-2 text-gray-900">
              {children}
            </h3>
          ),
          h4: ({ children }) => (
            <h4 className="text-base font-semibold mt-4 mb-2 text-gray-800">
              {children}
            </h4>
          ),
          h5: ({ children }) => (
            <h5 className="text-sm font-semibold mt-3 mb-1.5 text-gray-700">
              {children}
            </h5>
          ),
          h6: ({ children }) => (
            <h6 className="text-sm font-semibold mt-2 mb-1 text-gray-600">
              {children}
            </h6>
          ),
          
          // Unordered lists with proper spacing
          ul: ({ children }) => (
            <ul className="list-disc list-outside mb-3 space-y-2 ml-6 text-gray-800">
              {children}
            </ul>
          ),
          
          // Ordered lists
          ol: ({ children }) => (
            <ol className="list-decimal list-outside mb-3 space-y-2 ml-6 text-gray-800">
              {children}
            </ol>
          ),
          
          // List items
          li: ({ children }) => (
            <li className="text-gray-800 font-normal leading-7">
              {children}
            </li>
          ),
          
          // Inline code - matches modern chat interfaces
          code: ({ inline, className, children }: any) => {
            if (inline) {
              return (
                <code className="bg-gray-200 text-red-700 px-2 py-0.5 rounded text-sm font-mono font-normal break-words">
                  {children}
                </code>
              );
            }
            
            // Block code with syntax highlighting
            if (syntax_highlighting && className) {
              const match = /language-(\w+)/.exec(className);
              const language = match ? match[1] : 'text';
              
              try {
                return (
                  <SyntaxHighlighter
                    language={language}
                    style={atomDark}
                    className="rounded-lg mb-4 text-sm overflow-x-auto max-h-96"
                    showLineNumbers={true}
                    wrapLines={true}
                  >
                    {String(children).replace(/\n$/, '')}
                  </SyntaxHighlighter>
                );
              } catch (e) {
                console.warn(`Syntax highlighting failed for language: ${language}`, e);
              }
            }
            
            // Fallback: plain code block
            return (
              <code className={className || "font-mono text-sm font-normal"}>
                {children}
              </code>
            );
          },
          
          // Code blocks with dark background
          pre: ({ children }: any) => (
            <div className="bg-gray-950 text-gray-100 p-4 rounded-lg overflow-x-auto mb-4 text-sm overflow-y-auto max-h-96 border border-gray-800">
              <pre className="font-mono whitespace-pre-wrap break-words font-normal">
                {children}
              </pre>
            </div>
          ),
          
          // Blockquotes - subtle styling
          blockquote: ({ children }) => (
            <blockquote className="border-l-4 border-blue-400 pl-4 py-2 mb-4 text-gray-700 bg-blue-50/50 rounded-r font-normal italic">
              {children}
            </blockquote>
          ),
          
          // Links - subtle blue
          a: ({ href, children }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-700 hover:underline font-normal"
            >
              {children}
            </a>
          ),
          
          // Tables with clean styling, responsive, sticky headers
          table: ({ children }) => (
            <div className="overflow-x-auto mb-4 rounded-lg border border-gray-200 shadow-sm">
              <table className="w-full border-collapse bg-white" role="table">
                {children}
              </table>
            </div>
          ),
          
          // Table headers section - sticky on desktop
          thead: ({ children }) => (
            <thead className="sticky top-0 z-10 bg-gradient-to-r from-blue-50 to-indigo-50 border-b-2 border-blue-200">
              {children}
            </thead>
          ),
          
          // Table body section
          tbody: ({ children }) => (
            <tbody className="divide-y divide-gray-200">
              {children}
            </tbody>
          ),
          
          // Table rows
          tr: ({ children, isHeader }: any) => (
            <tr className={isHeader ? '' : 'hover:bg-gray-50 transition-colors'}>
              {children}
            </tr>
          ),
          
          // Table headers - improved styling
          th: ({ children }) => (
            <th className="border-r border-gray-200 last:border-r-0 px-4 py-3 bg-gradient-to-r from-blue-50 to-indigo-50 font-semibold text-gray-900 text-left text-sm whitespace-nowrap">
              {children}
            </th>
          ),
          
          // Table data cells - improved styling
          td: ({ children }: any) => (
            <td className="border-r border-gray-100 last:border-r-0 px-4 py-3 text-gray-800 font-normal text-sm break-words">
              {children}
            </td>
          ),
          
          // Horizontal rule
          hr: () => (
            <hr className="my-6 border-gray-300" />
          ),
          
          // Images with error handling
          img: ({ src, alt }: any) => {
            const hasError = imageErrors.has(src);
            
            if (hasError) {
              return (
                <div className="bg-gray-100 border border-gray-300 rounded p-4 text-center text-gray-600 text-sm my-4">
                  📷 Image not available: {alt || src}
                </div>
              );
            }
            
            return (
              <img
                src={src}
                alt={alt || 'Image'}
                onError={() => handleImageError(src)}
                className="max-w-full h-auto rounded-lg shadow-sm my-4 border border-gray-200"
                loading="lazy"
              />
            );
          },
        }}
        remarkPlugins={[remarkGfm, remarkMath]}
        rehypePlugins={[rehypeRaw, rehypeKatex]}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
