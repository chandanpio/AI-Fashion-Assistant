import { useState } from "react";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { atomDark } from "react-syntax-highlighter/dist/esm/styles/prism";

type Props = {
  language: string;
  code: string;
  filename?: string;
  copy_button?: boolean;
  line_numbers?: boolean;
};

export function CodeBlock({
  language,
  code,
  filename,
  copy_button = true,
  line_numbers = true,
}: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="flex flex-col gap-2 rounded-lg overflow-hidden border border-gray-200 dark:border-gray-700">
      {(filename || copy_button) && (
        <div className="flex items-center justify-between px-4 py-2 bg-gray-100 dark:bg-gray-800">
          {filename && <span className="text-sm font-mono font-medium text-gray-950">{filename}</span>}
          {copy_button && (
            <button
              onClick={handleCopy}
              className="px-3 py-1 text-xs font-medium text-white bg-blue-600 hover:bg-blue-700 rounded"
            >
              {copied ? "✓ Copied!" : "Copy"}
            </button>
          )}
        </div>
      )}
      
      <SyntaxHighlighter
        language={language}
        style={atomDark}
        showLineNumbers={line_numbers}
        customStyle={{ margin: 0, borderRadius: 0 }}
      >
        {code}
      </SyntaxHighlighter>
    </div>
  );
}
