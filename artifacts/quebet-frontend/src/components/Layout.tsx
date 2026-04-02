import { Link, useLocation } from "wouter";
import { Cpu } from "lucide-react";

const navLinks = [
  { href: "/", label: "Home" },
  { href: "/analyze", label: "Diagnose" },
  { href: "/risk", label: "Risk" },
  { href: "/debug", label: "Debug" },
  { href: "/component", label: "Component" },
  { href: "/image", label: "Image Analysis" },
  { href: "/smart", label: "Smart Analysis" },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const [location] = useLocation();

  return (
    <div className="min-h-screen circuit-bg">
      {/* Navbar */}
      <header className="border-b border-border/50 backdrop-blur-md sticky top-0 z-50 bg-background/75">
        <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-2.5 group">
            <div className="w-7 h-7 rounded-lg bg-primary/10 border border-primary/25 flex items-center justify-center
              group-hover:bg-primary/20 group-hover:border-primary/40 transition-all duration-200
              group-hover:shadow-[0_0_12px_rgba(50,200,120,0.2)]">
              <Cpu className="w-3.5 h-3.5 text-primary" />
            </div>
            <span className="font-bold text-sm tracking-wide text-foreground">QUEBET</span>
            <span className="text-[10px] font-mono text-muted-foreground/60 hidden sm:block">AI Engineer</span>
          </Link>

          {/* Nav links */}
          <nav className="flex items-center gap-0.5">
            {navLinks.map((link) => {
              const active = location === link.href;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-150 ${
                    active
                      ? "bg-primary/12 text-primary border border-primary/20"
                      : "text-muted-foreground hover:text-foreground hover:bg-muted/60"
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
