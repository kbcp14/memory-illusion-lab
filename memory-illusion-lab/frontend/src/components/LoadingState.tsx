import React from "react";
import { Loader2 } from "lucide-react";

interface Props {
  message?: string;
  className?: string;
}

export const LoadingState: React.FC<Props> = ({
  message = "Loading research data...",
  className = "",
}) => {
  return (
    <div className={`flex flex-col items-center justify-center py-12 px-4 text-center space-y-3 ${className}`}>
      <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center text-slate-800">
        <Loader2 className="w-5 h-5 animate-spin" />
      </div>
      <p className="text-xs font-medium text-slate-600">{message}</p>
    </div>
  );
};
