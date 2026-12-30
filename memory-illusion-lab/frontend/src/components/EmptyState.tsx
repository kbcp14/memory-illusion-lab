import React from "react";
import { Inbox } from "lucide-react";

interface Props {
  title?: string;
  message?: string;
  action?: React.ReactNode;
  className?: string;
}

export const EmptyState: React.FC<Props> = ({
  title = "No data available",
  message = "No observations or experiment records have been registered yet.",
  action,
  className = "",
}) => {
  return (
    <div className={`border border-dashed border-slate-200 rounded-2xl p-8 text-center space-y-3 ${className}`}>
      <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center text-slate-600 mx-auto">
        <Inbox className="w-5 h-5" />
      </div>
      <div className="space-y-1">
        <h4 className="text-sm font-semibold text-slate-800">{title}</h4>
        <p className="text-xs text-slate-600 max-w-sm mx-auto leading-relaxed">{message}</p>
      </div>
      {action && <div className="pt-2">{action}</div>}
    </div>
  );
};
