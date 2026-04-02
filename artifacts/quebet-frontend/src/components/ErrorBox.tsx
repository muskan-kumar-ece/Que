import { AlertCircle } from "lucide-react";

export default function ErrorBox({ message }: { message: string }) {
  return (
    <div className="flex items-start gap-3 p-4 rounded-lg border border-red-500/30 bg-red-500/8 text-red-400 animate-fade-in">
      <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
      <p className="text-sm">{message}</p>
    </div>
  );
}
