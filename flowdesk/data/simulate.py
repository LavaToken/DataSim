"""
Generate realistic simulated user event data for Flowdesk growth analytics.

Simulates user journeys through the acquisition funnel over a 90-day window,
with channel-specific conversion rates, device-based drop-off, multi-session
return visits, and A/B test variant assignment.
"""

import random
import uuid
from datetime import datetime, timedelta

import pandas as pd

# --- Configuration ---
TARGET_EVENTS = 5000
DAYS = 90
RANDOM_SEED = 42

FUNNEL = [
    "page_view",
    "cta_click",
    "signup_attempt",
    "signup_complete",
    "onboarding_complete",
    "feature_used",
    "upgraded_to_pro",
]

CHANNELS = ["organic", "paid_social", "referral", "direct"]
DEVICES = ["mobile", "desktop", "tablet"]

# Base conversion probability at each funnel step (desktop, organic baseline)
BASE_STEP_RATES = {
    "page_view": 1.0,
    "cta_click": 0.34,
    "signup_attempt": 0.68,
    "signup_complete": 0.62,
    "onboarding_complete": 0.78,
    "feature_used": 0.58,
    "upgraded_to_pro": 0.07,
}

# Channel quality multipliers — organic/referral convert better than paid social
CHANNEL_MULTIPLIER = {
    "organic": 1.0,
    "referral": 1.12,
    "direct": 0.92,
    "paid_social": 0.62,
}

# Device friction at signup steps — mobile users abandon more often
DEVICE_SIGNUP_MULTIPLIER = {
    "desktop": 1.0,
    "tablet": 0.82,
    "mobile": 0.52,
}

# A/B test: variant improves signup_complete conversion by ~14%
AB_VARIANT_LIFT = 1.14


def weighted_choice(items, weights):
    return random.choices(items, weights=weights, k=1)[0]


def new_session_id():
    return str(uuid.uuid4())[:8]


def new_user_id():
    return f"usr_{uuid.uuid4().hex[:10]}"


def jitter_rate(rate):
    """Add noise so conversion rates aren't perfectly uniform."""
    noise = random.uniform(-0.06, 0.06)
    return max(0.02, min(0.98, rate + noise))


def step_rate(event_name, channel, device, ab_variant):
    rate = BASE_STEP_RATES[event_name]
    rate *= CHANNEL_MULTIPLIER[channel]

    if event_name in ("signup_attempt", "signup_complete"):
        rate *= DEVICE_SIGNUP_MULTIPLIER[device]

    if event_name == "signup_complete" and ab_variant == "variant":
        rate *= AB_VARIANT_LIFT

    return jitter_rate(rate)


def random_timestamp(start, end):
    delta = end - start
    seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=seconds)


def simulate_user_journey(user_id, channel, device, ab_variant, start_date, end_date):
    """Walk a single user through the funnel, possibly across multiple sessions."""
    events = []
    session_id = new_session_id()
    ts = random_timestamp(start_date, end_date)

    # ~18% of users return for a second session (new page_view, may re-enter funnel)
    num_sessions = 2 if random.random() < 0.18 else 1

    for session_num in range(num_sessions):
        if session_num > 0:
            session_id = new_session_id()
            gap_days = random.randint(1, 14)
            ts = ts + timedelta(days=gap_days, hours=random.randint(0, 12))
            if ts > end_date:
                break

        reached = True
        for i, event_name in enumerate(FUNNEL):
            if i == 0:
                # Always log page_view at session start
                events.append(
                    {
                        "user_id": user_id,
                        "event_name": event_name,
                        "timestamp": ts.isoformat(),
                        "session_id": session_id,
                        "acquisition_channel": channel,
                        "device_type": device,
                        "ab_variant": ab_variant,
                    }
                )
                ts += timedelta(seconds=random.randint(5, 120))
                continue

            if not reached:
                break

            rate = step_rate(event_name, channel, device, ab_variant)
            if random.random() > rate:
                reached = False
                break

            events.append(
                {
                    "user_id": user_id,
                    "event_name": event_name,
                    "timestamp": ts.isoformat(),
                    "session_id": session_id,
                    "acquisition_channel": channel,
                    "device_type": device,
                    "ab_variant": ab_variant,
                }
            )

            # Realistic time gaps between funnel steps
            if event_name == "cta_click":
                ts += timedelta(seconds=random.randint(30, 300))
            elif event_name in ("signup_attempt", "signup_complete"):
                ts += timedelta(seconds=random.randint(60, 600))
            elif event_name == "onboarding_complete":
                ts += timedelta(minutes=random.randint(5, 45))
            elif event_name == "feature_used":
                ts += timedelta(hours=random.randint(1, 72))
            else:
                ts += timedelta(hours=random.randint(12, 168))

    return events


def generate_events():
    random.seed(RANDOM_SEED)
    start_date = datetime(2026, 2, 22)
    end_date = start_date + timedelta(days=DAYS)

    channel_weights = [0.38, 0.28, 0.14, 0.20]
    device_weights = [0.42, 0.48, 0.10]

    all_events = []
    user_count = 0

    # Generate users until we reach ~TARGET_EVENTS (with slight overshoot tolerance)
    while len(all_events) < TARGET_EVENTS:
        user_count += 1
        channel = weighted_choice(CHANNELS, channel_weights)
        device = weighted_choice(DEVICES, device_weights)
        ab_variant = weighted_choice(["control", "variant"], [0.5, 0.5])
        user_id = new_user_id()

        journey = simulate_user_journey(
            user_id, channel, device, ab_variant, start_date, end_date
        )
        all_events.extend(journey)

    # Trim to exactly TARGET_EVENTS and sort chronologically
    all_events = all_events[:TARGET_EVENTS]
    all_events.sort(key=lambda e: e["timestamp"])

    return pd.DataFrame(all_events)


def main():
    df = generate_events()
    output_path = __file__.replace("simulate.py", "events.csv")
    df.to_csv(output_path, index=False)

    print(f"Generated {len(df)} events for {df['user_id'].nunique()} unique users")
    print(f"Date range: {df['timestamp'].min()} → {df['timestamp'].max()}")
    print(f"Saved to {output_path}")

    # Quick funnel sanity check
    print("\nFunnel reach (unique users per stage):")
    for stage in FUNNEL:
        count = df[df["event_name"] == stage]["user_id"].nunique()
        print(f"  {stage}: {count}")


if __name__ == "__main__":
    main()
