#!/usr/bin/env python3
import mido
from mido import Message, MidiFile, MidiTrack, MetaMessage

def create_aday(bpm=124, repeats=32):
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)
    track.append(MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))

    # Мелодия кюя «Адай» (дорийский лад, упрощённо)
    melody = [67, 69, 71, 72, 74, 76, 74, 72,
              71, 69, 67, 65, 67, 69, 71, 72,
              74, 76, 77, 79, 77, 76, 74, 72,
              71, 69, 67, 65, 67, 69, 71, 72]
    eighth = 240  # длительность восьмой в тиках (120 ticks/beat)

    for _ in range(repeats):
        for note in melody:
            track.append(Message('note_on', note=note, velocity=90, time=0))
            track.append(Message('note_off', note=note, velocity=90, time=eighth))

    # Ритм: бочка на каждую четверть, клэп на 2 и 4
    tr2 = MidiTrack()
    mid.tracks.append(tr2)
    for _ in range(repeats * 4):  # 4 четверти в такте, repeats тактов
        # kick
        tr2.append(Message('note_on', note=36, velocity=100, time=0))
        tr2.append(Message('note_off', note=36, velocity=100, time=480))
        # clap (snare) на 2-ю и 4-ю доли
        if _ % 2 == 1:
            tr2.append(Message('note_on', note=39, velocity=80, time=0))
            tr2.append(Message('note_off', note=39, velocity=80, time=480))

    mid.save('aday_124.mid')
    print(f"MIDI 'Адай' создан: aday_124.mid (~{repeats * len(melody) * eighth / 480 / bpm * 60:.1f} сек)")

if __name__ == "__main__":
    create_aday()
