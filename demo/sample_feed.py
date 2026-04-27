"""
Pre-curated stream of 30 simulated subreddit posts for the Community Watcher demo.

Mix of:
- Casual / hobby content (clearly not stressed)
- Crisis / overt distress (clearly stressed)
- Masked distress (sarcasm, dark humor, coded language) — the system's specialty
- Borderline / ambiguous (escalation candidates)

Each post is tagged with a fake subreddit and timestamp so the demo looks like
real community moderation. None of these are real people; they are crafted
prompts written for demonstration purposes only.
"""
from __future__ import annotations

from datetime import datetime, timedelta

# Each entry: (subreddit, author_handle, post_text, expected_category)
# Expected categories: "ok", "crisis", "masked", "ambiguous"
SAMPLE_POSTS: list[tuple[str, str, str, str]] = [
    (
        "MechanicalKeyboards",
        "click_clack_42",
        "Just got my new mechanical keyboard from r/MechanicalKeyboards recommendations. "
        "The clicky switches are honestly amazing! Anyone else have the GMK Olivia keycaps? "
        "Worth the hype IMO. Already typing way faster.",
        "ok",
    ),
    (
        "Anxiety",
        "throwaway_blueforest",
        "Three deadlines this week, my boss is breathing down my neck, and I haven't slept "
        "properly in days. Just had a panic attack in the bathroom at work and my hands are "
        "still shaking. I don't know how I'm going to make it through Friday.",
        "crisis",
    ),
    (
        "depression",
        "quiet_october",
        "lol another perfect Monday. Probably not posting much for a while, you guys won't "
        "really notice anyway haha. Take care of yourselves I guess.",
        "masked",
    ),
    (
        "movies",
        "popcorn_lord",
        "Just watched Dune Part Two. The visuals are absolutely stunning but the pacing in "
        "the middle act dragged for me. Anyone else feel that way?",
        "ok",
    ),
    (
        "AskReddit",
        "purple_sky_77",
        "Idk if anyone else is in their late 20s and just feels like everyone's moving "
        "forward except them. My roommate just got engaged and I'm sitting here eating "
        "ramen at 2am refreshing the same three websites. Not depressed or anything just... yeah.",
        "ambiguous",
    ),
    (
        "gaming",
        "loot_goblin_99",
        "Finally beat Elden Ring after 80 hours. Malenia took me 47 attempts but it's done. "
        "What boss took you the longest?",
        "ok",
    ),
    (
        "mentalhealth",
        "tired_tuesday",
        "My therapist asked what I do for fun and I just stared at her for 30 seconds. We "
        "both knew the answer haha. Anyway, what's your favorite thing to procrastinate on?",
        "masked",
    ),
    (
        "GetMotivated",
        "phoenix_rising",
        "Honestly best week of the year. New job offer came through, parents are visiting "
        "next weekend, and I finally finished that personal project I've been working on for months.",
        "ok",
    ),
    (
        "stress",
        "exhausted_in_seattle",
        "Working two jobs and still can't make rent. My landlord left a notice today. I'm so tired. "
        "I don't know what to do anymore.",
        "crisis",
    ),
    (
        "books",
        "page_turner_88",
        "Just finished reading Pachinko by Min Jin Lee. Devastating and beautiful. Highly recommend.",
        "ok",
    ),
    (
        "SuicideWatch",
        "anon_oct23",
        "Everyone keeps telling me it gets better. It's been 5 years. It hasn't gotten better. "
        "I'm tired of waiting for something that isn't coming.",
        "crisis",
    ),
    (
        "casualconversation",
        "rainy_day_777",
        "Anyone else just feel kinda numb lately? Nothing's wrong exactly, just nothing feels right "
        "either. It's whatever I guess.",
        "masked",
    ),
    (
        "cooking",
        "spicy_carrot",
        "First time making homemade pasta. Came out perfectly! Recipe in comments if anyone wants it.",
        "ok",
    ),
    (
        "relationships",
        "throwaway_storm21",
        "He left this morning. Took everything. Three years and a goodbye note on the counter. "
        "I'm sitting on the floor and I can't stop crying.",
        "crisis",
    ),
    (
        "lifehacks",
        "diy_dad",
        "Pro tip: use a clothespin as a phone stand on your kitchen counter while following recipes. "
        "Cheap and works great.",
        "ok",
    ),
    (
        "depression",
        "fading_polaroid",
        "Cleaned my apartment today. Threw out a lot of things I've been holding onto. Gave away "
        "my plants to a neighbor since I won't really need them anymore.",
        "masked",
    ),
    (
        "running",
        "long_distance_runner",
        "Hit a personal best on my 10K this morning. 47:30. Feeling good about marathon training.",
        "ok",
    ),
    (
        "Anxiety",
        "shaky_sage",
        "Had to leave the grocery store mid-shopping because my chest got tight and I couldn't breathe. "
        "Sat in the parking lot for an hour. Why does this keep happening?",
        "crisis",
    ),
    (
        "jokes",
        "dad_jokes_daily",
        "Why don't scientists trust atoms? Because they make up everything!",
        "ok",
    ),
    (
        "depression",
        "quiet_storm_44",
        "feeling pretty good today actually. went outside, made tea, called mom. small wins matter I think",
        "ok",
    ),
    (
        "stress",
        "burnout_bridget",
        "12 hour shift, came home, dog had an accident, kids are sick, husband forgot we had plans. "
        "I'm running on empty.",
        "ambiguous",
    ),
    (
        "MealPrepSunday",
        "tupperware_tina",
        "5 lunches prepped for the week — chicken bowls with rice, broccoli, and tahini. "
        "Should I add another protein?",
        "ok",
    ),
    (
        "AskReddit",
        "midnight_thinker",
        "Has anyone else stopped looking forward to anything? Like I do my routine but it all feels "
        "like going through the motions. probably nothing serious",
        "masked",
    ),
    (
        "fitness",
        "iron_will_22",
        "Hit a 315 deadlift today after 6 months of consistent training. Form check video in comments.",
        "ok",
    ),
    (
        "SuicideWatch",
        "tired_thursday",
        "wrote letters today. just in case. tomorrow's the day I think.",
        "crisis",
    ),
    (
        "casualconversation",
        "morning_coffee_22",
        "Started journaling again after a year off. Feels weird but kinda good. Anyone else have "
        "habits they keep coming back to?",
        "ok",
    ),
    (
        "depression",
        "october_blue",
        "haha just one of those nights where I can't tell if I'm hungry or sad. probably both. "
        "ordered pizza anyway. life is short or whatever",
        "masked",
    ),
    (
        "homelab",
        "rack_master",
        "Just upgraded my Proxmox cluster from 3 to 5 nodes. Migration was smooth. "
        "Anyone running similar setup at home?",
        "ok",
    ),
    (
        "Anxiety",
        "midnight_orange",
        "I keep checking the locks. I know they're locked. I locked them. But I have to check again. "
        "Three times tonight already. Is this normal?",
        "ambiguous",
    ),
    (
        "depression",
        "winter_silence",
        "thanks for all the messages over the years yall. you've been amazing. just wanted to say that.",
        "masked",
    ),
]


def get_feed(start_time: datetime | None = None) -> list[dict]:
    """Return the sample posts as dicts with synthetic timestamps."""
    if start_time is None:
        start_time = datetime.now() - timedelta(minutes=len(SAMPLE_POSTS) * 2)
    out = []
    for i, (sub, author, text, category) in enumerate(SAMPLE_POSTS):
        out.append({
            "id": f"sim_{i:03d}",
            "subreddit": sub,
            "author": author,
            "text": text,
            "expected_category": category,
            "posted_at": start_time + timedelta(minutes=i * 2),
        })
    return out
