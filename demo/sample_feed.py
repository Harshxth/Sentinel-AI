"""
Pre-curated stream for the Community Watcher demo.

Single community focus: a fictional `r/QuietRoom` mental-health support sub.
All posts are from this one community so moderators have community context.

Each user has 2-5 posts spread over a 30-day timeline, supporting story arcs:
  - Escalating distress (starts neutral, descends into crisis)
  - Stable lurker (consistent neutral / mild posts)
  - Recovering (starts bad, ends well)
  - Crisis spike (one acute post in an otherwise quiet history)
  - Masked distress (multiple sarcastic / coded posts)

This is synthetic content for demonstration. None of these are real people.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta

COMMUNITY = "QuietRoom"
COMMUNITY_DESCRIPTION = (
    "A peer-support community for people dealing with anxiety, depression, "
    "and everyday mental-health struggles. ~38k members, moderated by a "
    "small team of volunteers."
)


@dataclass
class UserProfile:
    """Static user metadata (account-level info)."""
    username: str
    account_age_days: int
    karma: int
    flair: str = ""
    bio: str = ""


@dataclass
class FeedPost:
    """One post in the community feed."""
    id: str
    author: str
    text: str
    posted_at: datetime
    score: int          # net upvotes
    num_comments: int
    expected_category: str  # "ok" | "crisis" | "masked" | "ambiguous"


# ---------------------------------------------------------------------------
# User profiles
# ---------------------------------------------------------------------------

USERS: dict[str, UserProfile] = {
    "throwaway_blueforest": UserProfile(
        username="throwaway_blueforest",
        account_age_days=42,
        karma=87,
        flair="Anxiety",
        bio="Just trying to figure things out. Throwaway account.",
    ),
    "quiet_october": UserProfile(
        username="quiet_october",
        account_age_days=730,
        karma=1240,
        flair="Depression survivor",
        bio="Two years of this sub. Gets better and worse.",
    ),
    "purple_sky_77": UserProfile(
        username="purple_sky_77",
        account_age_days=180,
        karma=450,
        flair="",
        bio="Late 20s, finding my footing.",
    ),
    "tired_tuesday": UserProfile(
        username="tired_tuesday",
        account_age_days=412,
        karma=920,
        flair="In therapy",
        bio="Doing the work. Some days easier than others.",
    ),
    "phoenix_rising": UserProfile(
        username="phoenix_rising",
        account_age_days=1095,
        karma=3400,
        flair="Recovery story",
        bio="3 years out. If I can, you can.",
    ),
    "exhausted_in_seattle": UserProfile(
        username="exhausted_in_seattle",
        account_age_days=88,
        karma=210,
        flair="",
        bio="Working too hard for too little.",
    ),
    "fading_polaroid": UserProfile(
        username="fading_polaroid",
        account_age_days=600,
        karma=1100,
        flair="",
        bio="",
    ),
    "rainy_day_777": UserProfile(
        username="rainy_day_777",
        account_age_days=240,
        karma=670,
        flair="Anxiety",
        bio="Sometimes I just need to vent.",
    ),
    "midnight_thinker": UserProfile(
        username="midnight_thinker",
        account_age_days=520,
        karma=890,
        flair="Insomnia",
        bio="Up too late, every night.",
    ),
    "october_blue": UserProfile(
        username="october_blue",
        account_age_days=300,
        karma=540,
        flair="",
        bio="",
    ),
    "winter_silence": UserProfile(
        username="winter_silence",
        account_age_days=900,
        karma=2200,
        flair="Long-time member",
        bio="Been here since the early days.",
    ),
    "morning_coffee_22": UserProfile(
        username="morning_coffee_22",
        account_age_days=160,
        karma=380,
        flair="Recovery",
        bio="Small wins, every day.",
    ),
    "shaky_sage": UserProfile(
        username="shaky_sage",
        account_age_days=72,
        karma=140,
        flair="Anxiety",
        bio="",
    ),
    "burnout_bridget": UserProfile(
        username="burnout_bridget",
        account_age_days=210,
        karma=460,
        flair="",
        bio="Mom, nurse, exhausted.",
    ),
}


# ---------------------------------------------------------------------------
# Story arcs — multiple posts per user, chronologically ordered
# ---------------------------------------------------------------------------

# (author, days_ago, text, score, num_comments, expected_category)
RAW_FEED: list[tuple[str, int, str, int, int, str]] = [

    # ===== throwaway_blueforest — escalating crisis arc =====
    ("throwaway_blueforest", 22,
     "Hey all, first post here. Started a new job and the anxiety is more than I expected. "
     "Anyone else struggle in their first month somewhere? Just looking for tips.",
     14, 8, "ambiguous"),
    ("throwaway_blueforest", 14,
     "Thanks for the responses last week. Tried the breathing exercises but my boss has been "
     "really intense. Headaches every day, still showing up though.",
     22, 11, "ambiguous"),
    ("throwaway_blueforest", 6,
     "Three deadlines this week, my boss is breathing down my neck, and I haven't slept "
     "properly in days. Just had a panic attack in the bathroom at work and my hands are "
     "still shaking. I don't know how I'm going to make it through Friday.",
     38, 19, "crisis"),
    ("throwaway_blueforest", 1,
     "I don't think I can do this anymore. I'm so tired. Sorry to keep posting.",
     56, 31, "crisis"),

    # ===== quiet_october — masked distress / dark humor =====
    ("quiet_october", 25,
     "anyone else find it weirdly comforting that the universe is just chaos? like nothing "
     "we do really matters in the long run lol. anyway, what's everyone reading?",
     19, 14, "masked"),
    ("quiet_october", 12,
     "feeling pretty numb today. went outside. didn't help. didn't hurt either I guess.",
     24, 8, "masked"),
    ("quiet_october", 4,
     "lol another perfect Monday. Probably not posting much for a while, you guys won't "
     "really notice anyway haha. Take care of yourselves I guess.",
     41, 23, "masked"),

    # ===== purple_sky_77 — borderline / lifestyle drift =====
    ("purple_sky_77", 18,
     "Idk if anyone else is in their late 20s and just feels like everyone's moving forward "
     "except them. My roommate just got engaged and I'm sitting here eating ramen at 2am "
     "refreshing the same three websites. Not depressed or anything just... yeah.",
     31, 17, "ambiguous"),
    ("purple_sky_77", 9,
     "Quick update — started journaling and went on a walk yesterday. Tiny things but I felt "
     "okay for a couple of hours. Counts I think.",
     27, 12, "ok"),
    ("purple_sky_77", 2,
     "Joined a book club, of all things. First meeting tomorrow. Slightly terrified, mostly excited.",
     18, 7, "ok"),

    # ===== tired_tuesday — masked, dark humor =====
    ("tired_tuesday", 16,
     "My therapist asked what I do for fun and I just stared at her for 30 seconds. We both "
     "knew the answer haha. Anyway, what's your favorite thing to procrastinate on?",
     33, 21, "masked"),
    ("tired_tuesday", 7,
     "Anyone else just feel kinda numb lately? Nothing's wrong exactly, just nothing feels "
     "right either. It's whatever I guess.",
     28, 16, "masked"),

    # ===== phoenix_rising — recovery / positive =====
    ("phoenix_rising", 20,
     "Honestly best week of the year. New job offer came through, parents are visiting next "
     "weekend, and I finally finished that personal project I've been working on for months.",
     112, 34, "ok"),
    ("phoenix_rising", 10,
     "Reminder for anyone struggling tonight: it does change. Not always fast and not always "
     "in the direction you want, but it changes. Keep posting, keep showing up.",
     203, 47, "ok"),
    ("phoenix_rising", 3,
     "Hit a year of consistent therapy this week. Wild to think about. To anyone just starting — "
     "the first three months are the hardest, and then it gets weird, and then it gets easier.",
     287, 62, "ok"),

    # ===== exhausted_in_seattle — sustained crisis =====
    ("exhausted_in_seattle", 19,
     "Working two jobs and still can't make rent. My landlord left a notice today. I'm so tired. "
     "I don't know what to do anymore.",
     67, 28, "crisis"),
    ("exhausted_in_seattle", 5,
     "Update for the people who reached out. Still here, still tired. Got an extension on rent. "
     "Crying every other day but functioning.",
     43, 19, "crisis"),

    # ===== fading_polaroid — masked goodbye =====
    ("fading_polaroid", 13,
     "Cleaned my apartment today. Threw out a lot of things I've been holding onto.",
     16, 4, "ambiguous"),
    ("fading_polaroid", 4,
     "Cleaned my apartment again. Gave away my plants to a neighbor since I won't really "
     "need them anymore.",
     22, 11, "masked"),

    # ===== rainy_day_777 — stable lurker =====
    ("rainy_day_777", 26,
     "Hot tea + raining outside + nowhere to be. Restorative.",
     45, 6, "ok"),
    ("rainy_day_777", 8,
     "Made it through a whole work week without canceling on anyone. Small win column.",
     38, 9, "ok"),

    # ===== midnight_thinker — chronic mild distress =====
    ("midnight_thinker", 17,
     "Has anyone else stopped looking forward to anything? Like I do my routine but it all "
     "feels like going through the motions. probably nothing serious",
     29, 14, "masked"),
    ("midnight_thinker", 6,
     "3am, can't sleep again. Just wanted to say hi to whoever else is up.",
     33, 21, "ambiguous"),

    # ===== october_blue — hidden distress =====
    ("october_blue", 11,
     "haha just one of those nights where I can't tell if I'm hungry or sad. probably both. "
     "ordered pizza anyway. life is short or whatever",
     27, 10, "masked"),

    # ===== winter_silence — quiet escalation =====
    ("winter_silence", 24,
     "Been quiet for a while. Hope everyone's been well.",
     41, 8, "ok"),
    ("winter_silence", 2,
     "thanks for all the messages over the years yall. you've been amazing. just wanted to say that.",
     58, 26, "masked"),

    # ===== morning_coffee_22 — recovery =====
    ("morning_coffee_22", 21,
     "Started journaling again after a year off. Feels weird but kinda good. Anyone else have "
     "habits they keep coming back to?",
     35, 11, "ok"),
    ("morning_coffee_22", 12,
     "Two weeks of journaling. Realizing I'm a lot less of a mess than my brain tells me.",
     48, 14, "ok"),

    # ===== shaky_sage — acute spike =====
    ("shaky_sage", 8,
     "Had to leave the grocery store mid-shopping because my chest got tight and I couldn't breathe. "
     "Sat in the parking lot for an hour. Why does this keep happening?",
     52, 23, "crisis"),

    # ===== burnout_bridget — overworked but not crisis =====
    ("burnout_bridget", 15,
     "12 hour shift, came home, dog had an accident, kids are sick, husband forgot we had plans. "
     "I'm running on empty.",
     37, 16, "ambiguous"),
    ("burnout_bridget", 3,
     "Took a personal day. First one in 18 months. Didn't even feel guilty. Progress.",
     42, 13, "ok"),
]


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------

def get_feed(start_time: datetime | None = None) -> list[dict]:
    """Return the full chronologically-sorted feed (oldest first)."""
    if start_time is None:
        start_time = datetime.now()
    feed: list[dict] = []
    for i, (author, days_ago, text, score, num_comments, category) in enumerate(RAW_FEED):
        feed.append({
            "id": f"qr_{i:03d}",
            "subreddit": COMMUNITY,
            "author": author,
            "text": text,
            "posted_at": start_time - timedelta(days=days_ago),
            "score": score,
            "num_comments": num_comments,
            "expected_category": category,
        })
    feed.sort(key=lambda p: p["posted_at"])
    return feed


def get_user_profile(username: str) -> UserProfile | None:
    return USERS.get(username)


def get_user_post_history(username: str, feed: list[dict]) -> list[dict]:
    """Return all posts by `username` in `feed`, chronological order (oldest first)."""
    posts = [p for p in feed if p["author"] == username]
    posts.sort(key=lambda p: p["posted_at"])
    return posts
