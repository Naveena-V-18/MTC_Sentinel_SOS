from gtts import gTTS
import os

# The professional warning message
# English: "Warning! Please move inside the bus. Footboard travel is dangerous."
# Tamil: "எச்சரிக்கை! தயவுசெய்து பேருந்துக்குள் செல்லுங்கள். படியில் பயணம் செய்வது ஆபத்தானது."

warning_text = "Warning! Please move inside the bus. Footboard travel is dangerous. எச்சரிக்கை! தயவுசெய்து பேருந்துக்குள் செல்லுங்கள். படியில் பயணம் செய்வது ஆபத்தானது."

print("Generating professional Tamil/English warning...")
tts = gTTS(text=warning_text, lang='ta') # 'ta' for Tamil support

# Create assets folder if it doesn't exist
if not os.path.exists("assets"):
    os.makedirs("assets")

tts.save("assets/warning.mp3")
print("Success! 'assets/warning.mp3' has been created.")