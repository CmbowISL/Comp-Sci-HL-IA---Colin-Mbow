import random
from array import array
import pygame

class Audio:
    def __init__(self, settings):
        self.settings = settings
        self.sounds = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            rate, size, channels = pygame.mixer.get_init()
            if size == -16:
                self.sounds["shoot"] = self.make_sound(rate, channels, 0.08, noise=True)
                self.sounds["hit"] = self.make_sound(rate, channels, 0.1, start=500, end=200)
                self.sounds["pickup"] = self.make_sound(rate, channels, 0.15, start=600, end=1200)
        except pygame.error:
            self.sounds = {}

    def make_sound(self, rate, channels, length, start=0, end=0, noise=False):
        samples = array("h")
        count = int(rate * length)
        phase = 0
        for i in range(count):
            progress = i / count
            loudness = (1 - progress) * 0.4
            if noise:
                value = random.uniform(-1, 1)
            else:
                phase += (start + (end - start) * progress) / rate
                value = 1 if phase % 1 < 0.5 else -1
            sample = int(value * loudness * 32767)
            for _ in range(channels):
                samples.append(sample)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            sound.set_volume(self.settings["master_volume"] * self.settings["sfx_volume"])
            sound.play()
