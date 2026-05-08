"""AI coaching service with pre-written tips and placeholder for real AI integration."""

import random

from config import CLAUDE_API_KEY, IDEAL_WPM_MIN, IDEAL_WPM_MAX


# Pre-written coaching tips organized by category
COACHING_TIPS = {
    "filler_reduction": [
        "Try pausing for 2 seconds instead of saying 'um'. Silence is powerful and shows confidence.",
        "Record yourself in daily conversations to become aware of your filler word patterns.",
        "Practice the 'pause and breathe' technique: when you feel a filler coming, take a breath instead.",
        "Replace filler words with purposeful transitions like 'Next,' 'Additionally,' or 'Furthermore.'",
        "Slow down your speaking pace - rushing often leads to more filler words.",
        "Practice your speech 5 times before delivering it. Familiarity reduces fillers naturally.",
        "Ask a friend to raise their hand each time you use a filler word during practice.",
        "Use the Toastmasters 'Ah Counter' technique on yourself during everyday conversations.",
    ],
    "pace_too_fast": [
        "Your pace is above the ideal range. Aim for 130-150 WPM for maximum audience comprehension.",
        "Try marking natural pause points in your speech notes with a // symbol.",
        "Practice speaking to a metronome app set to your target WPM to build muscle memory.",
        "Remember: your audience needs time to process your ideas. Slow down at key points.",
        "Use rhetorical questions to naturally slow your pace and engage the audience.",
        "Try the 'chunking' technique: deliver ideas in small groups with pauses between them.",
    ],
    "pace_too_slow": [
        "Your pace is slightly below the ideal range. Try to add more energy and momentum.",
        "Practice with a timer to build awareness of your speaking speed.",
        "Vary your pace - speed up for exciting parts and slow down for emphasis.",
        "Reduce overly long pauses between sentences to maintain audience engagement.",
        "Record yourself and listen back - you may be pausing longer than you realize.",
    ],
    "pace_ideal": [
        "Your speaking pace is in the ideal range of 120-150 WPM. Great job maintaining this rhythm.",
        "Continue to vary your pace within this range for emphasis and engagement.",
        "Your pacing allows the audience to follow and absorb your message effectively.",
    ],
    "vocabulary_low": [
        "Try to expand your vocabulary by reading more diverse material.",
        "Use a thesaurus to find alternatives for frequently repeated words in your speeches.",
        "Practice describing the same concept using different words to build vocabulary flexibility.",
        "Read your speech aloud and circle any word that appears more than 3 times. Find alternatives.",
        "Learn one new word per day and try to use it in conversation.",
    ],
    "vocabulary_high": [
        "Your vocabulary variety is excellent. You are using a rich range of words.",
        "Your diverse word choice keeps the audience engaged and demonstrates command of the topic.",
        "Continue balancing sophisticated vocabulary with clear, accessible language.",
    ],
    "general_improvement": [
        "Join a Toastmasters meeting at least twice a month to maintain consistent practice.",
        "Watch TED talks and analyze what makes those speakers effective.",
        "Practice impromptu speaking with Table Topics to build quick-thinking skills.",
        "Record every speech and review it within 24 hours for maximum learning.",
        "Set a specific, measurable goal for each speech (e.g., 'No more than 3 filler words').",
        "Practice in front of a mirror to improve body language awareness.",
        "Ask for written evaluations and review them before your next speech.",
        "Start a speech journal to track your goals, progress, and insights.",
    ],
    "structure": [
        "Use the classic 3-point structure: Tell them what you will say, say it, then tell them what you said.",
        "Start with a hook: a question, quote, startling statistic, or brief story.",
        "End with a clear call to action - tell the audience exactly what you want them to do.",
        "Use transitions between your main points to guide the audience through your speech.",
        "Practice your opening and closing more than any other part of the speech.",
    ],
    "confidence": [
        "Power posing for 2 minutes before a speech can boost your confidence levels.",
        "Arrive early and familiarize yourself with the speaking space.",
        "Focus on your message, not yourself. Passion for your topic overcomes nervousness.",
        "Visualize a successful delivery before you speak. Mental rehearsal is powerful.",
        "Remember: the audience wants you to succeed. They are on your side.",
    ],
}


def get_coaching_feedback(analysis_results):
    """Generate coaching feedback based on speech analysis results.

    If a valid Claude API key is configured, this would call the Claude API
    for personalized coaching. Otherwise, returns curated tips.

    Args:
        analysis_results: dict from speech_analyzer.analyze_speech()

    Returns:
        dict with coaching feedback sections.
    """
    if CLAUDE_API_KEY and CLAUDE_API_KEY != "your-claude-api-key-here":
        return _ai_coaching(analysis_results)
    else:
        return _rule_based_coaching(analysis_results)


def _rule_based_coaching(analysis):
    """Generate coaching tips based on analysis results using pre-written tips."""
    tips = []
    focus_areas = []

    filler_rate = analysis.get("filler_rate", 0)
    wpm = analysis.get("wpm", 0)
    vocab = analysis.get("vocabulary_score", 0)
    overall = analysis.get("overall_score", 0)

    # Filler word coaching
    if filler_rate > 2:
        focus_areas.append("Filler Word Reduction")
        selected = random.sample(
            COACHING_TIPS["filler_reduction"],
            min(3, len(COACHING_TIPS["filler_reduction"]))
        )
        tips.extend(selected)

        # Specific filler word advice
        filler_counts = analysis.get("filler_counts", {})
        if filler_counts:
            top_filler = max(filler_counts, key=filler_counts.get)
            tips.append(
                f"Your most common filler is '{top_filler}' "
                f"({filler_counts[top_filler]} times). Focus on eliminating this one first."
            )
    elif filler_rate > 0:
        tips.append(
            f"Good job keeping fillers low at {filler_rate}/min. "
            f"Keep working to eliminate them completely."
        )

    # Pace coaching
    if wpm > IDEAL_WPM_MAX:
        focus_areas.append("Speaking Pace")
        selected = random.sample(
            COACHING_TIPS["pace_too_fast"],
            min(2, len(COACHING_TIPS["pace_too_fast"]))
        )
        tips.extend(selected)
        tips.append(
            f"Your pace of {wpm} WPM is above the ideal range of "
            f"{IDEAL_WPM_MIN}-{IDEAL_WPM_MAX} WPM. Aim to reduce by "
            f"{int(wpm - IDEAL_WPM_MAX)} WPM."
        )
    elif wpm < IDEAL_WPM_MIN:
        focus_areas.append("Speaking Pace")
        selected = random.sample(
            COACHING_TIPS["pace_too_slow"],
            min(2, len(COACHING_TIPS["pace_too_slow"]))
        )
        tips.extend(selected)
    else:
        tips.extend(
            random.sample(COACHING_TIPS["pace_ideal"], 1)
        )

    # Vocabulary coaching
    if vocab < 0.55:
        focus_areas.append("Vocabulary Variety")
        selected = random.sample(
            COACHING_TIPS["vocabulary_low"],
            min(2, len(COACHING_TIPS["vocabulary_low"]))
        )
        tips.extend(selected)
    elif vocab >= 0.65:
        tips.extend(
            random.sample(COACHING_TIPS["vocabulary_high"], 1)
        )

    # Add general tips
    tips.extend(
        random.sample(COACHING_TIPS["general_improvement"], 2)
    )

    # Add structure or confidence tips
    if overall < 70:
        tips.extend(random.sample(COACHING_TIPS["structure"], 1))
        tips.extend(random.sample(COACHING_TIPS["confidence"], 1))

    # Build summary
    if overall >= 85:
        summary = "Excellent speech! You are performing at a high level."
    elif overall >= 70:
        summary = "Good speech with room for improvement. Focus on the areas highlighted below."
    elif overall >= 50:
        summary = "Solid effort! There are several areas where targeted practice will help you improve."
    else:
        summary = "Keep practicing! Every speech is a step toward improvement. Focus on the key areas below."

    return {
        "summary": summary,
        "overall_score": overall,
        "focus_areas": focus_areas if focus_areas else ["General Improvement"],
        "tips": tips,
        "method": "rule-based",
    }


def _ai_coaching(analysis):
    """Generate personalized coaching feedback using Claude API."""
    import json

    try:
        import anthropic
    except ImportError:
        # If anthropic is not installed, fall back to rule-based
        return _rule_based_coaching(analysis)

    try:
        client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

        filler_counts = analysis.get("filler_counts", {})
        filler_detail = ", ".join(
            f"'{word}': {count}" for word, count in filler_counts.items()
        ) if filler_counts else "None detected"

        prompt = f"""You are an expert Toastmasters speech coach. Analyze the following speech performance data and provide personalized, actionable coaching feedback.

Speech Performance Data:
- Words per minute (WPM): {analysis.get('wpm', 0)} (ideal range: {IDEAL_WPM_MIN}-{IDEAL_WPM_MAX})
- Filler word rate: {analysis.get('filler_rate', 0)} per minute
- Total filler words: {analysis.get('total_fillers', 0)}
- Filler words breakdown: {filler_detail}
- Vocabulary variety score: {analysis.get('vocabulary_score', 0):.2f} (1.0 = all unique words)
- Overall score: {analysis.get('overall_score', 0):.1f}/100

Respond with a JSON object (no markdown, no code fences) in this exact format:
{{
    "summary": "A 2-3 sentence overall assessment of the speech performance",
    "focus_areas": ["Area 1", "Area 2", "Area 3"],
    "tips": [
        "Specific actionable tip 1",
        "Specific actionable tip 2",
        "Specific actionable tip 3",
        "Specific actionable tip 4",
        "Specific actionable tip 5"
    ]
}}

Provide exactly 5 specific, actionable tips. Be encouraging but honest. Reference the speaker's actual data in your tips."""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text.strip()

        # Try to parse JSON from the response
        # Handle cases where Claude wraps in ```json blocks
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
            response_text = response_text.strip()

        parsed = json.loads(response_text)

        return {
            "summary": parsed.get("summary", "Analysis complete."),
            "overall_score": analysis.get("overall_score", 0),
            "focus_areas": parsed.get("focus_areas", ["General Improvement"]),
            "tips": parsed.get("tips", []),
            "method": "claude-ai",
        }

    except Exception as e:
        # On any error (API, parsing, etc.), fall back to rule-based
        print(f"Claude API error, falling back to rule-based: {e}")
        result = _rule_based_coaching(analysis)
        result["method"] = "rule-based (claude-fallback)"
        return result

