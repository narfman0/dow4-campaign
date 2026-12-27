"""Who speaks how. A voice is a description; tools/voice.py turns it into a reference clip and speaks every line with that clip.

"moods" = one reference clip each: (how it is spoken, the words of the clip). The words carry the acting: a clip of a tired man
makes every line of that mood tired."""

CAST = {
    "vael": {"voice": "A man of about fifty with a very deep, resonant bass-baritone voice and an educated British accent. A veteran military commander in heavy armour, chest voice, restrained, grave, cinematic film acting.", "moods": {
        "calm": ("He speaks slowly and quietly, weary but in full control, with weight on every word.", "We have held this wall for nineteen days. I will not ask you for a twentieth. I will only tell you what is behind us, and let you decide."),
        "order": ("He gives urgent battlefield orders, loud, hard and commanding, voice raised to a shout.", "Form on me! Close the line, and hold it! Whatever comes through that gate, it does not pass us!"),
        "broken": ("He speaks very low and slowly, close to a whisper, grief held down, long pauses.", "I carried him here myself. He did not weigh very much. I had thought he would be heavier than that.")}},
    "ossian": {"voice": "An old man of about seventy with a deep, gravelly, dry bass voice and a soft Scottish-tinged British accent. A priest-warrior, intelligent, gentle and unsettling at once, intimate cinematic film acting.", "moods": {
        "calm": ("He speaks quietly, thoughtfully, almost tenderly, like a confessor late at night.", "I have sat with a great many men at the end. They do not ask for much. Most of them only want somebody to tell them what time it is."),
        "fallen": ("He speaks with serene, ecstatic, menacing calm, slowly, smiling, much deeper than a human voice should be.", "There you are. I have been waiting such a long time to be found. Come closer, all of you. There is room for everyone here."),
        "dying": ("He is dying and speaks in a weak, breathy, confused whisper with little air.", "Is somebody there? I heard the door, I think. It is very kind of you to come. It has got so cold in here.")}},
    "marek": {"voice": "A man of about fifty-five with a rough, warm, hoarse working-class Yorkshire Northern English accent. An exhausted infantry colonel who smokes too much, plain-spoken and human, natural film acting.", "moods": {
        "calm": ("He speaks plainly and quietly, tired, with a dry sort of humour underneath.", "We lost the kitchen first. Funny what you miss. I had lads who would have walked into the guns for a hot cup of something."),
        "alarm": ("He shouts in fear and urgency, voice cracking.", "Get back! Get away from it, all of you! Close the doors! For pity's sake, close the doors now!")}},
    "tal": {"voice": "A man of about forty with a thin, precise, dry tenor voice, a clipped British accent and an oddly even rhythm, like an archivist who has lived among machines.", "moods": {
        "calm": ("He speaks exactly and evenly, politely, faintly amused, with unease underneath.", "The instrument was calibrated twice. I then calibrated the man who had calibrated it. The number did not change, and that is what worried me.")}},
    "magos": {"voice": "A very deep, slow, hollow, emotionless male voice, ancient and mechanical, British accent, every word separate and equally heavy.", "moods": {
        "calm": ("He speaks without any feeling at all, slowly.", "The work continues. The work has always continued. You are standing in the place where the work will be.")}},
    "idris": {"voice": "A man of about forty with a warm, open, rich baritone voice and a light Welsh accent. An officer with an easy, friendly manner, cinematic film acting.", "moods": {
        "calm": ("He speaks softly in wonder, relaxed, almost dreamy.", "You should come up here and see it. There is a wind off the hills, and somebody down there has started to sing. I had forgotten that people do that.")}},
    "priest": {"voice": "A very old man with a cracked, high, trembling voice and a British accent, leading a prayer in a stone church.", "moods": {
        "calm": ("He chants the words slowly like a litany, solemn and devout.", "Saint of the long road, walk with us. Saint of the small light, go before us. Lead every one of us home.")}},
    "vox": {"voice": "A man of about thirty-five with a clear, clipped, professional baritone voice and a British accent, a naval officer speaking on the radio.", "moods": {
        "calm": ("He speaks crisply, formally, holding back his dismay.", "Surface, this is flight control. We have your signal. The second lift is delayed. I am sorry, sir. I have nothing better to tell you.")}},
    "bells": {"voice": "A neutral, breathy, ageless voice whispering very close to the ear, neither man nor woman, British accent.", "moods": {
        "calm": ("It whispers slowly, tenderly, patient and hungry.", "We have been counting. We are very good at counting. We never lose anybody. We only ever find one more.")}},
}

SPEAKER = {"speaker_companymaster": "vael", "speaker_chaplain": "ossian", "speaker_guardveteran": "marek", "speaker_techpriest": "tal", "speaker_magosboss": "magos",
           "speaker_governor": "priest", "speaker_intercessor_br": "idris", "speaker_lieutenant": "vox", "speaker_voices": "bells"}


# shown with the portrait; without these the game writes the names of its own characters
NAMES = {"speaker_companymaster": "Captain Vael", "speaker_chaplain": "Chaplain Ossian", "speaker_guardveteran": "Colonel Marek", "speaker_techpriest": "Enginseer Tal", "speaker_magosboss": "The Magos",
         "speaker_governor": "Priest", "speaker_intercessor_br": "Captain Idris", "speaker_lieutenant": "Fleet Command", "speaker_voices": "The Bells"}


def spoken(speaker, text, scene=""):
    """(who, mood, words to say) for a line of the script"""
    who, mood, say = SPEAKER.get(speaker), "calm", text.replace("...", " ").strip()
    if not say:
        return None, None, None
    if who == "vael":
        if text.startswith(("Ossian!", "Blood Ravens!", "Fall back.")):
            mood = "order"
        elif scene.startswith("order") or text.startswith(("I burned what", "I came here to save", "Yes.", "I know.", "Mark.")) or scene in ("leaves", "stays", "falls"):
            mood = "broken"
    if who == "marek" and text.startswith(("Pilot.", "Captain. Your voice")):
        mood = "alarm"
    if who == "ossian":
        if scene == "order":
            mood = "dying"
        elif scene == "order_gift" or scene == "taken" and "Colonel" not in text or text.startswith(("Oh. It is so quiet", "One gift", "Two gifts", "Three gifts", "And you gave it nothing", "Come in, then")):
            mood = "fallen"
    if who == "bells" and len(say.split()) > 5:  # the last ending: the bells have his voice
        who, mood = "vael", "broken"
    return who, mood, say
