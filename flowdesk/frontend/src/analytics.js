/**
 * Lightweight frontend event tracker.
 * Logs to console for now — swap for Segment/Amplitude in production.
 */
export function trackEvent(eventName, properties = {}) {
  const payload = {
    event_name: eventName,
    timestamp: new Date().toISOString(),
    ...properties,
  }
  console.log('[Flowdesk Analytics]', payload)
}
