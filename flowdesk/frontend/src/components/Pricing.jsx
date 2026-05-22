import { useEffect, useRef } from 'react'
import { trackEvent } from '../analytics'

const tiers = [
  {
    name: 'Free',
    price: '$0',
    period: 'forever',
    description: 'For individuals getting started with async workflows.',
    features: ['Up to 3 projects', '50 tasks', 'Basic integrations'],
    recommended: false,
  },
  {
    name: 'Pro',
    price: '$12',
    period: 'per user / mo',
    description: 'For professionals who need depth without complexity.',
    features: ['Unlimited projects', 'Priority support', 'Advanced automations', 'Custom views'],
    recommended: true,
  },
  {
    name: 'Team',
    price: '$28',
    period: 'per user / mo',
    description: 'For distributed teams that run on async rhythm.',
    features: ['Everything in Pro', 'Team analytics', 'SSO & admin controls', 'Dedicated onboarding'],
    recommended: false,
  },
]

export default function Pricing() {
  const sectionRef = useRef(null)
  const hasTracked = useRef(false)

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !hasTracked.current) {
          hasTracked.current = true
          trackEvent('pricing_view')
        }
      },
      { threshold: 0.3 }
    )

    if (sectionRef.current) observer.observe(sectionRef.current)
    return () => observer.disconnect()
  }, [])

  return (
    <section ref={sectionRef} className="px-6 py-24 md:px-12 lg:px-20">
      <div className="mx-auto max-w-6xl">
        <hr className="mb-16 border-flow-border" />

        <div className="mb-16 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="mb-4 font-mono text-[11px] uppercase tracking-[0.35em] text-flow-muted">
              — Pricing
            </p>
            <h2 className="font-display text-4xl md:text-5xl">Simple, honest tiers.</h2>
          </div>
          <p className="max-w-xs text-sm text-flow-muted md:text-right">
            Start free. Upgrade when your team outgrows the basics.
          </p>
        </div>

        <div className="grid gap-6 md:grid-cols-3 md:gap-4">
          {tiers.map((tier, i) => (
            <article
              key={tier.name}
              className={`flex flex-col border p-8 transition-colors ${
                tier.recommended
                  ? 'border-flow-accent bg-flow-surface md:-mt-4 md:mb-4'
                  : 'border-flow-border bg-transparent'
              } ${i === 0 ? 'md:mt-8' : ''}`}
            >
              {tier.recommended && (
                <span className="mb-4 font-mono text-[10px] uppercase tracking-[0.3em] text-flow-accent">
                  Recommended
                </span>
              )}
              <h3 className="font-display text-2xl">{tier.name}</h3>
              <div className="mt-4 flex items-baseline gap-2">
                <span className="font-display text-4xl">{tier.price}</span>
                <span className="font-mono text-[11px] uppercase tracking-wider text-flow-muted">
                  {tier.period}
                </span>
              </div>
              <p className="mt-4 text-sm text-flow-muted">{tier.description}</p>
              <ul className="mt-8 flex-1 space-y-3">
                {tier.features.map((f) => (
                  <li key={f} className="flex items-start gap-2 text-sm">
                    <span className="mt-0.5 text-flow-accent">—</span>
                    {f}
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </div>
    </section>
  )
}
