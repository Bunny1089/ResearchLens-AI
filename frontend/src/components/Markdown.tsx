import React from 'react';

interface MarkdownProps {
  content: string;
}

export const Markdown: React.FC<MarkdownProps> = ({ content }) => {
  if (!content) return null;

  // Split lines
  const lines = content.split('\n');
  const elements: React.ReactNode[] = [];
  
  let inList = false;
  let listItems: string[] = [];
  let listKey = 0;
  
  let inTable = false;
  let tableHeaders: string[] = [];
  let tableRows: string[][] = [];
  let tableKey = 0;

  const renderTextWithFormatting = (text: string) => {
    // Basic bold **text** parsing
    const parts = text.split(/(\*\*.*?\*\*)/g);
    return parts.map((part, idx) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={idx} className="font-bold text-white">{part.slice(2, -2)}</strong>;
      }
      // Simple code `code` parsing
      const subParts = part.split(/(`.*?`)/g);
      return subParts.map((sub, sIdx) => {
        if (sub.startsWith('`') && sub.endsWith('`')) {
          return <code key={sIdx} className="bg-slate-900 px-1.5 py-0.5 rounded text-indigo-400 font-mono text-xs border border-slate-800">{sub.slice(1, -1)}</code>;
        }
        return sub;
      });
    });
  };

  const flushList = () => {
    if (listItems.length > 0) {
      elements.push(
        <ul key={`list-${listKey++}`} className="list-disc pl-5 space-y-1 mb-4 text-slate-300">
          {listItems.map((item, idx) => (
            <li key={idx}>{renderTextWithFormatting(item)}</li>
          ))}
        </ul>
      );
      listItems = [];
      inList = false;
    }
  };

  const flushTable = () => {
    if (tableHeaders.length > 0 || tableRows.length > 0) {
      elements.push(
        <div key={`table-${tableKey++}`} className="overflow-x-auto mb-4 border border-slate-800 rounded-xl">
          <table className="min-w-full divide-y divide-slate-800 text-xs">
            <thead className="bg-slate-900/60 font-outfit text-slate-300">
              <tr>
                {tableHeaders.map((h, idx) => (
                  <th key={idx} className="px-4 py-3 text-left font-semibold">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 bg-slate-950/20 text-slate-300">
              {tableRows.map((row, rIdx) => (
                <tr key={rIdx} className="hover:bg-slate-900/30">
                  {row.map((cell, cIdx) => (
                    <td key={cIdx} className="px-4 py-3 leading-relaxed">{renderTextWithFormatting(cell)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
      tableHeaders = [];
      tableRows = [];
      inTable = false;
    }
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();

    // Table parsing
    if (line.startsWith('|')) {
      flushList();
      inTable = true;
      const cells = line.split('|').map(c => c.trim()).filter((_, idx, arr) => idx > 0 && idx < arr.length - 1);
      
      // Check if it's separator row
      if (line.includes('---') || line.includes(':---')) {
        continue;
      }
      
      if (tableHeaders.length === 0) {
        tableHeaders = cells;
      } else {
        tableRows.push(cells);
      }
      continue;
    } else {
      if (inTable) {
        flushTable();
      }
    }

    // Header parsing
    if (line.startsWith('#')) {
      flushList();
      const match = line.match(/^(#{1,6})\s*(.*)$/);
      if (match) {
        const level = match[1].length;
        const text = match[2];
        
        if (level === 1) {
          elements.push(<h1 key={i} className="text-2xl font-bold font-outfit text-white mt-6 mb-3 border-b border-slate-800 pb-2">{renderTextWithFormatting(text)}</h1>);
        } else if (level === 2) {
          elements.push(<h2 key={i} className="text-xl font-semibold font-outfit text-white mt-5 mb-2">{renderTextWithFormatting(text)}</h2>);
        } else {
          elements.push(<h3 key={i} className="text-lg font-semibold font-outfit text-white mt-4 mb-2">{renderTextWithFormatting(text)}</h3>);
        }
        continue;
      }
    }

    // Unordered List parsing
    if (line.startsWith('- ') || line.startsWith('* ')) {
      inList = true;
      listItems.push(line.slice(2));
      continue;
    } else {
      if (inList) {
        flushList();
      }
    }

    // Empty lines
    if (line === '') {
      continue;
    }

    // Regular Paragraph
    elements.push(
      <p key={i} className="mb-4 text-slate-300 leading-relaxed text-sm">
        {renderTextWithFormatting(line)}
      </p>
    );
  }

  // Final flush
  flushList();
  flushTable();

  return <div className="markdown-container">{elements}</div>;
};
