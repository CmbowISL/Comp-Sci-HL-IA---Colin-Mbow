# Sound effects, made by the code itself out of simple beeps and noise, so the game doesn't need any sound files
import random
from array import array
import pygame

class Audio:
    def __init__(self, settings):
        self.settings = settings # Volume is read from the settings every time, so moving a slider works straight away
        self.sounds = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            rate, size, channels = pygame.mixer.get_init()
            if size == -16: # 16 bit sound, which is what make_sound builds
                self.sounds["shoot"] = self.make_sound(rate, channels, 0.08, noise=True)
                self.sounds["hit"] = self.make_sound(rate, channels, 0.1, start=500, end=200)
                self.sounds["pickup"] = self.make_sound(rate, channels, 0.15, start=600, end=1200)
        except pygame.error: # No sound card or sound driver, the game still works, just silently
            self.sounds = {}

    def make_sound(self, rate, channels, length, start=0, end=0, noise=False):
        samples = array("h") # "h" = 16 bit whole numbers, one per sample
        count = int(rate * length) # rate = samples per second
        phase = 0
        for i in range(count):
            progress = i / count # 0 at the start of the sound, 1 at the end
            loudness = (1 - progress) * 0.4 # Fades out
            if noise:
                value = random.uniform(-1, 1) # Random noise sounds like a gunshot
            else:
                phase += (start + (end - start) * progress) / rate # Pitch slides from start to end
                value = 1 if phase % 1 < 0.5 else -1 # Square wave, a simple retro beep
            sample = int(value * loudness * 32767) # 32767 is the loudest a 16 bit sample can be
            for _ in range(channels): # Same sample for the left and right speaker
                samples.append(sample)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            sound.set_volume(self.settings["master_volume"] * self.settings["sfx_volume"])
            sound.play()
