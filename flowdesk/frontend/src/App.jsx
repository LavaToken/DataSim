import { useEffect } from 'react'
import { trackEvent } from './analytics'
import Hero from './components/Hero'
import Features from './components/Features'
import Pricing from './components/Pricing'
import Signup from './components/Signup'

export default function App() {
  useEffect(() => {
    trackEvent('page_view', { page: 'landing' })
  }, [])

  return (
    <div className="min-h-screen bg-flow-bg text-flow-text">
      <header className="fixed top-0 z-50 w-full border-b border-flow-border/50 bg-flow-bg/90 backdrop-blur-sm">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5 md:px-12 lg:px-20">
          <span className="font-display text-xl tracking-tight">
            Flow<span className="text-flow-accent">desk</span>
          </span>
          <nav className="hidden gap-8 font-mono text-[11px] uppercase tracking-[0.2em] text-flow-muted md:flex">
            <a href="#features" className="transition-colors hover:text-flow-text">
              Features
            </a>
            <a href="#pricing" className="transition-colors hover:text-flow-text">
              Pricing
            </a>
            <a href="#signup" className="transition-colors hover:text-flow-text">
              Sign up
            </a>
          </nav>
        </div>
      </header>

      <main className="pt-20">
        <Hero />
        <div id="features">
          <Features />
        </div>
        <div id="pricing">
          <Pricing />
        </div>
        <Signup />
      </main>

      <footer className="border-t border-flow-border px-6 py-12 md:px-12 lg:px-20">
        <div className="mx-auto flex max-w-6xl flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <span className="font-display text-lg">
            Flow<span className="text-flow-accent">desk</span>
          </span>
          <p className="font-mono text-[11px] uppercase tracking-widest text-flow-muted">
            Built for teams who ship asynchronously
          </p>
        </div>
      </footer>
    </div>
  )
}
