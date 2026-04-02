import type { LucideIcon } from "lucide-react";

interface Props {
  icon: LucideIcon;
  title: string;
  description: string;
  iconColor?: string;
}

export default function EmptyState({ icon: Icon, title, description, iconColor = "text-muted-foreground/30" }: Props) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center animate-fade-in">
      <div className="w-16 h-16 rounded-2xl border border-border bg-muted/20 flex items-center justify-center mb-4">
        <Icon className={`w-7 h-7 ${iconColor}`} />
      </div>
      <p className="font-semibold text-foreground/50 mb-1">{title}</p>
      <p className="text-sm text-muted-foreground max-w-xs">{description}</p>
    </div>
  );
}
