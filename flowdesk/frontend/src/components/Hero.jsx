import { trackEvent } from '../analytics'

export default function Hero() {
  const handleCtaClick = () => {
    trackEvent('cta_click', { location: 'hero' })
    document.getElementById('signup')?.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <section className="relative min-h-[90vh] overflow-hidden px-6 pt-16 pb-24 md:px-12 lg:px-20">
      {/* Background word — asymmetric anchor */}
      <div
        className="pointer-events-none absolute -right-8 top-24 select-none font-display text-[clamp(6rem,18vw,14rem)] leading-none text-flow-border/80"
        aria-hidden="true"
      >
        async
      </div>

      {/* Geometric accent */}
      <div
        className="pointer-events-none absolute left-[8%] top-[42%] h-48 w-48 border border-flow-accent/20 rotate-12"
        aria-hidden="true"
      />

      <div className="relative z-10 mx-auto max-w-6xl">
        <p
          className="animate-fade-up mb-8 font-mono text-[11px] uppercase tracking-[0.35em] text-flow-muted"
          style={{ animationDelay: '0.1s' }}
        >
          — Task management, rethought
        </p>

        <h1
          className="animate-fade-up max-w-3xl font-display text-[clamp(2.75rem,6vw,5.5rem)] leading-[1.05] tracking-tight"
          style={{ animationDelay: '0.25s' }}
        >
          Work that moves at the speed of thought, not meetings.
        </h1>

        <p
          className="animate-fade-up mt-8 max-w-lg text-base leading-relaxed text-flow-muted md:ml-24 md:text-lg"
          style={{ animationDelay: '0.4s' }}
        >
          Flowdesk is a minimal task tool built for async-first remote teams.
          Capture context, assign with clarity, ship without the standup tax.
        </p>

        <div
          className="animate-fade-up mt-12 flex flex-col gap-4 sm:flex-row sm:items-center md:ml-12"
          style={{ animationDelay: '0.55s' }}
        >
          <button
            onClick={handleCtaClick}
            className="group inline-flex items-center gap-3 border border-flow-accent bg-transparent px-8 py-4 font-mono text-xs uppercase tracking-[0.2em] text-flow-text transition-all duration-200 hover:-translate-y-0.5 hover:bg-flow-accent hover:text-flow-bg"
          >
            Start Free Trial
            <span className="transition-transform group-hover:translate-x-1">→</span>
          </button>
          <span className="font-mono text-[11px] uppercase tracking-widest text-flow-muted">
            No credit card · 14-day trial
          </span>
        </div>
      </div>
    </section>
  )
}
