import React from 'react';
import { Wrench } from 'lucide-react';

interface ToolCallProps {
  name: string;
  args: string;
}

const ToolCall: React.FC<ToolCallProps> = ({ name, args }) => {
  return (
    <div className="flex items-center gap-2 p-2 my-2 bg-blue-50 border border-blue-200 rounded-lg text-sm text-blue-800">
      <Wrench size={16} />
      <span>
        <strong>Tool Call:</strong> {name}({args})
      </span>
    </div>
  );
};

export default ToolCall;

