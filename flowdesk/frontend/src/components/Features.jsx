const features = [
  {
    index: '01',
    title: 'Context-rich tasks',
    description:
      'Every task carries its own thread — decisions, links, and blockers live where the work happens. No more hunting through Slack.',
  },
  {
    index: '02',
    title: 'Async by default',
    description:
      'Status updates replace standups. Team members across time zones stay aligned without synchronous overhead.',
  },
  {
    index: '03',
    title: 'Focused views',
    description:
      'One inbox. One board. No feature bloat. Flowdesk shows you what matters today and gets out of your way.',
  },
]

export default function Features() {
  return (
    <section className="px-6 py-24 md:px-12 lg:px-20">
      <div className="mx-auto max-w-6xl">
        <hr className="mb-16 border-flow-border" />

        <p className="mb-12 font-mono text-[11px] uppercase tracking-[0.35em] text-flow-muted">
          — Features
        </p>

        <div className="grid gap-16 md:grid-cols-3 md:gap-8">
          {features.map((feature, i) => (
            <article
              key={feature.index}
              className={`${i === 1 ? 'md:mt-16' : ''}`}
            >
              <span className="font-mono text-sm text-flow-accent">{feature.index}</span>
              <h3 className="mt-4 font-display text-2xl md:text-3xl">{feature.title}</h3>
              <p className="mt-4 text-sm leading-relaxed text-flow-muted">
                {feature.description}
              </p>
            </article>
          ))}
        </div>
      </div>
    </section>
  )
}
