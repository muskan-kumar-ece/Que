import { Link, useLocation } from "wouter";
import { Cpu } from "lucide-react";

const navLinks = [
  { href: "/", label: "Home" },
  { href: "/analyze", label: "Diagnose" },
  { href: "/risk", label: "Risk" },
  { href: "/debug", label: "Debug" },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const [location] = useLocation();

  return (
    <div className="min-h-screen circuit-bg">
      {/* Navbar */}
      <header className="border-b border-border/60 backdrop-blur-sm sticky top-0 z-50 bg-background/80">
        <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2 group">
            <div className="w-7 h-7 rounded-md bg-primary/10 border border-primary/30 flex items-center justify-center glow-green group-hover:bg-primary/20 transition-colors">
              <Cpu className="w-4 h-4 text-primary" />
            </div>
            <span className="font-bold text-sm tracking-wide text-foreground">QUEBET</span>
          </Link>
          <nav className="flex items-center gap-1">
            {navLinks.map((link) => {
              const active = location === link.href;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                    active
                      ? "bg-primary/15 text-primary"
                      : "text-muted-foreground hover:text-foreground hover:bg-muted"
                  }`}
                >
                  {link.label}
                </Link>
              );
            })}
          </nav>
        </div>
      </header>

      {/* Page content */}
      <main className="max-w-5xl mx-auto px-4 py-10">{children}</main>
    </div>
  );
}
