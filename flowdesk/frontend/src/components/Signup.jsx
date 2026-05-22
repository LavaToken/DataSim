import { useState } from 'react'
import { trackEvent } from '../analytics'

export default function Signup() {
  const [email, setEmail] = useState('')
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!email.trim()) return

    trackEvent('signup_attempt', { email: email.trim() })

    // Simulate successful signup
    setTimeout(() => {
      trackEvent('signup_complete', { email: email.trim() })
      setSubmitted(true)
    }, 400)
  }

  return (
    <section id="signup" className="px-6 py-24 md:px-12 lg:px-20">
      <div className="mx-auto max-w-6xl">
        <hr className="mb-16 border-flow-border" />

        <div className="grid gap-16 md:grid-cols-2 md:items-start">
          <div className="md:pt-8">
            <p className="mb-4 font-mono text-[11px] uppercase tracking-[0.35em] text-flow-muted">
              — Get started
            </p>
            <h2 className="font-display text-4xl md:text-5xl">
              Your team&apos;s async workspace awaits.
            </h2>
            <p className="mt-6 max-w-md text-sm leading-relaxed text-flow-muted">
              Join teams who replaced daily standups with clear, written updates.
              Set up takes under two minutes.
            </p>
          </div>

          <div className="md:ml-8">
            {submitted ? (
              <div className="border border-flow-accent p-10">
                <p className="font-mono text-[11px] uppercase tracking-[0.3em] text-flow-accent">
                  Welcome aboard
                </p>
                <p className="mt-4 font-display text-2xl">
                  Check your inbox to confirm your account.
                </p>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="border border-flow-border p-10">
                <label
                  htmlFor="email"
                  className="block font-mono text-[11px] uppercase tracking-[0.25em] text-flow-muted"
                >
                  Work email
                </label>
                <input
                  id="email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  className="mt-3 w-full border-b border-flow-border bg-transparent py-3 font-mono text-flow-text placeholder:text-flow-muted/50 outline-none focus:border-flow-accent"
                />
                <button
                  type="submit"
                  className="group mt-8 inline-flex w-full items-center justify-center gap-3 border border-flow-accent bg-transparent px-8 py-4 font-mono text-xs uppercase tracking-[0.2em] text-flow-text transition-all duration-200 hover:-translate-y-0.5 hover:bg-flow-accent hover:text-flow-bg"
                >
                  Create account
                  <span className="transition-transform group-hover:translate-x-1">→</span>
                </button>
              </form>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
